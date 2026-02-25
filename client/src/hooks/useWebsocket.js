import { useEffect, useReducer, useRef, useState } from "react"
import useSearchZustand from "../context/SearchZustand"
import useWindowContentZustand from "../context/WindowContentZustand"

import Decimal from "decimal.js"


export default function useWebsocket(){
    const groupReducer = (state, action) => {
        switch (action.type) {
            case "SUBSCRIBE":
                const exists = state.some(
                    g => g.group === action.payload.group
                )
                if (!exists) {
                    return [...state, {
                        group: action.payload.group,
                        symbol: action.payload.symbol,
                        exchange: action.payload.exchange
                    }]
                }
                return state
            case "UNSUBSCRIBE":
                return state.filter(group => group !== action.payload.group)
            case "RESET":
                return []
            default:
                return state
        }
    }

    const [websocketVersion, setWebsocketVersion] = useState(0)
    const websocket = useRef(null)
    const [subscribedGroups, dispatchGroup] = useReducer(groupReducer, [])

    useEffect(() => {
        console.log("Subscribed Groups: ", subscribedGroups)
    }, [subscribedGroups])

    const {websocketId} = useSearchZustand()

    const appendWindowContent = useWindowContentZustand((state) => state.appendWindowContent)
    const updateWindowContent = useWindowContentZustand((state) => state.updateWindowContent)

    const timeoutRef = useRef(null)
    const HEARTBEAT_TIMEOUT = 20000

    const heartbeatTimeout = () => {
        if (timeoutRef.current) {
            clearTimeout(timeoutRef.current)
        }

        websocket.current.send(JSON.stringify({action: "heartbeat-pong", status: "ok"}))

        timeoutRef.current = setTimeout(() => {
            console.warn("Missed heartbeat by interval time: ", Date.now())
            websocket.current?.close()
        }, HEARTBEAT_TIMEOUT)
    }

    const actionMAP = new Map([
        ["info", handleInfo],
        ["error", handleError],
        ["heartbeat_ping", handleHeartbeatPing],
        ["task_update_data", handleTaskUpdateData],
        ["task_append_timeseries", handleTaskAppendTimeseries],
        ["task_append_live_data", handleTaskAppendLiveData]
    ])

    function handleInfo(payload){
        console.log("Message Info: ", payload.message)
    }

    function handleError(payload){
        console.error("Message Error: ", payload.message)
    }

    function handleHeartbeatPing(payload){
        // console.log("heartbeat response time: ", Date.now()-sendHeartbeatRef.current )
        // console.log("Remaining timeout time: ", HEARTBEAT_TIMEOUT-(Date.now()-sendHeartbeatRef.current))
        // console.log("Heartbeat receiving Time: ", Date.now())
        console.log("Message: heartbeat-pong Status: ", payload.status)
        heartbeatTimeout()
    }

    function handleTaskUpdateData(payload){
        const windowContent = useWindowContentZustand.getState().windowContent
        //console.log("task_update_data")
        //console.log("window content: ", windowContent[message.window_number])
        if (payload.task_id === windowContent[payload.window_number].task_id) {
            updateWindowContent(payload.windowNumber, {data : payload.data})
        }
        console.log("New task data: ", payload.data)
    }

    function handleTaskAppendTimeseries(payload){
        const windowContent = useWindowContentZustand.getState().windowContent
        //console.log("starting task append timeseries")
        //console.log("window number: ", message.window_number)
        //console.log("task_id: ", message.task_id)
        //console.log("window_content task_id: ", windowContent[message.window_number].task_id)
        //console.log("window content: ", windowContent[message.window_number])
        //console.log("window content full: ", windowContent)
        if (payload.task_id === windowContent[payload.window_number].task_id) {
            //console.log("task id correct")
            //console.log("message data: ", message.data)
            let parsedData = payload.data.map(data => ({
                datetime: new Date(data.datetime),
                open: new Decimal(data.open).toNumber(),
                high: new Decimal(data.high).toNumber(),
                low: new Decimal(data.low).toNumber(),
                close: new Decimal(data.close).toNumber(),
                volume: data.volume !== "None" ? new Decimal(data.volume).toNumber() : null
            }))

            appendWindowContent(payload.window_number, payload.interval, parsedData)
            //console.log("Append task data: ", parsedData)
        }
        //console.log("Data saved hopefully correct ;)")
    }

    function handleTaskAppendLiveData(payload){
        if (!payload.symbol || !payload.price || !payload.timestamp) return

        const windowContent = useWindowContentZustand.getState().windowContent
        const index = windowContent.findIndex(item => item.groupname === payload.groupname)
        const data = {price : payload.price, timestamp : payload.timestamp}

        console.log("Append liveData: ", data)
        appendWindowContent(index, "liveData", data)
    }

    useEffect(() => {
        websocket.current = new WebSocket("ws://localhost:8000/ws/connect")

        websocket.current.onopen = () => {
            console.log("WebSocket opened")
            websocket.current.send(JSON.stringify({ action: "internal-sub", group: websocketId}))
            subscribedGroups.forEach(({group, symbol, exchange}) => {
                websocket.current?.send(JSON.stringify({ action: "subscribe-api", group: group, symbol: symbol, exchange: exchange}))
            })
        }

        websocket.current.onmessage = (e) => {
            try {
                const payload = JSON.parse(e.data)
                const action = payload.action
                console.log("Message from server: ", payload)

                if (actionMAP.get(action)){
                    actionMAP.get(action)(payload)
                } else {
                    console.error("No valid action: ", action)
                }
            }

            catch (e) {
                console.error("Invalid JSON or update error: ", e)
            }
        }

        websocket.current.onclose = () => {
            console.warn("WebSocket closed - reconnecting ...")
            setWebsocketVersion(v => v+1)
        }

        websocket.current.onerror = (e) => {
            console.error("WebSocket error: ", e)
        }

        return () => {
            if (timeoutRef.current) {
                clearTimeout(timeoutRef.current)
            }
            console.log("heartbeat interval cleared")
            
            if (websocket.readyState === WebSocket.OPEN) {
                subscribedGroups.forEach(({group, symbol, exchange}) => { 
                    websocket.current?.send(JSON.stringify({ action: "unsubscribe-api", group: group, symbol: symbol, exchange: exchange}))
                })
            }
            websocket.current?.close()
        }
    //eslint-disable-next-line
    }, [websocketVersion])

    function ws_subscribe(symbol, exchange) {
        //console.log("ws_subscribe")
        const group = exchange ? `${symbol}-${exchange}` : symbol
        const clean_group = group.replace(/\//g, "-")
        //console.log("group: ", group)
        //console.log("clean_group: ", clean_group)
        websocket.current.send(JSON.stringify({ action: "subscribe-api", group: clean_group, symbol: symbol, exchange: exchange}))
        dispatchGroup({ type: "SUBSCRIBE", payload: {group, symbol, exchange}})
        //console.log("Subscribed Groups: ", subscribedGroups)
    }

    function ws_unsubscribe(symbol, exchange) {
        //console.log("ws_unsubscribe")
        const group = exchange ? `${symbol}-${exchange}` : symbol
        const clean_group = group.replace(/\//g, "-")
        websocket.current.send(JSON.stringify({ action: "unsubscribe-api", clean_group, symbol, exchange}))
        dispatchGroup({ type: "UNSUBSCRIBE", payload: {group}})
        //console.log("Subscribed Groups: ", subscribedGroups)
    }

    return {ws_subscribe, ws_unsubscribe}
}