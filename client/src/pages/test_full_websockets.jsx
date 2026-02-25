import React, {useEffect, useRef, useReducer} from "react";

export default function Websockets() {
    const liveDataReducer = (state, action) => {
        switch (action.type) {
            case 'UPDATE_SYMBOL':
            return {
                ...state,
                [action.payload.groupname]: {
                    symbol: action.payload.symbol,
                    price: action.payload.price,
                    timestamp: action.payload.timestamp
                }
            }
            case 'UNSUBSCRIBE': {
                const {group} = action.payload
                if (!(group in state)) return state
                const newState = {...state}
                delete newState[action.payload.group]
                return newState
            }
            case 'RESET':
                return {}
            default:
                return state
        }
    }

    const groupReducer = (state, action) => {
        switch (action.type) {
            case 'SUBSCRIBE':
                return [...new Set([...state, action.payload.group])]
            case 'UNSUBSCRIBE':
                return state.filter(group => group !== action.payload.group)
            case 'RESET':
                return []
            default:
                return state
        }
    }

    const websocket =  useRef(null)
    const [liveData, dispatchLive] = useReducer(liveDataReducer, {})
    const [subscribedGroups, dispatchGroup] = useReducer(groupReducer, [])
    
    useEffect(() => {
        websocket.current = new WebSocket('ws://localhost:8000/ws/connect2')

        websocket.current.onopen = () => {
            console.log("WebSocket connected")
            websocket.current.send(JSON.stringify({ message: "Hello from React"}))
        }

        websocket.current.onmessage = (e) => {
            console.log(e)
            try {
                const message = JSON.parse(e.data)
                if (!message.symbol || !message.price || !message.timestamp) return
                dispatchLive ({
                    type: 'UPDATE_SYMBOL',
                    payload: {
                        groupname: message.groupname,
                        symbol: message.symbol,
                        exchange: message.exchange,
                        price: message.price,
                        timestamp: message.timestamp
                    }
                })}
            catch (e) {
                console.error('Invalid JSON or update error: ', e)
            }
        }

        websocket.current.onerror = (e) => {
            console.error('WebSocket error: ', e)
        }

        return () => {
            subscribedGroups.forEach(group => {
                websocket.current?.send(JSON.stringify({action: 'unsubscribe', group}))
            })
            websocket.current?.close()
        }
    }, [])

    function subscribe(group, symbol, exchange) {
        websocket.current.send(JSON.stringify({ action: 'subscribe', group, symbol, exchange}))
        dispatchGroup({ type: 'SUBSCRIBE', payload: {group}})
        console.log('Subscribed Groups: ', subscribedGroups)
        console.log('Live Data: ', liveData)
    }

    function unsubscribe(group, symbol, exchange) {
        websocket.current.send(JSON.stringify({action: 'unsubscribe', group, symbol, exchange}))
        dispatchGroup({ type: 'UNSUBSCRIBE', payload: {group}})
        dispatchLive({ type: 'UNSUBSCRIBE', payload: {group}})
        console.log('Subscribed Groups: ', subscribedGroups)
        console.log('Live Data: ', liveData)
    }

    return (
        <div className="Websocket">
            <h1>Websocket Test 2</h1>
            <button onClick={() => subscribe('EUR-USD', 'EUR/USD')}>Subscribe cur</button>
            <button onClick={() => unsubscribe('EUR-USD', 'EUR/USD')}>Unsubscribe cur</button> <br />
            <button onClick={() => subscribe('AAPL-NASDAQ', 'AAPL', 'NASDAQ')}>Subscribe a</button> 
            <button onClick={() => unsubscribe('AAPL-NASDAQ', 'AAPL', 'NASDAQ')}>Unsubscribe a</button><br />
            {Object.entries(liveData).map(([groupname, data]) => (
                data.price && data.timestamp ? (
                    <div key={groupname}>
                        <h2>{data.symbol || groupname}</h2>
                        <p>Price: {data.price}</p>
                        <p>Updated: {data.timestamp}</p>
                    </div>
                ) : null
                
            ))}
        </div>
    )
}

    