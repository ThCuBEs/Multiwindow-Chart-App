import React, { useEffect, useRef, useState } from "react";

export default function Websocket() {
    const websocket = useRef(null)
    const [counter, setCounter] = useState(null)

    useEffect(() => {
        websocket.current = new WebSocket('ws://localhost:8000/ws/connect')

        websocket.current.onopen = () => {
            console.log("WebSoecket connected")
            websocket.current.send(JSON.stringify({ message: "Hello from React"}))
        }

        websocket.current.onmessage = (e) => {
            const data = JSON.parse(e.data)
            if (data.counter !== undefined) {
                setCounter(data.counter)
            }
            console.log("Message from server: ", data, " with: ", counter)
        }

        return () => {
            websocket.current.close()
        }
    }, [])

    return (
        <div>
            <h1>WebSocket Example</h1> <br /> <br />
            <span>Counter value: {counter}</span>
        </div>
    )
}