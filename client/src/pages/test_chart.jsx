import React, {useEffect, useRef} from "react";
import Plot from "react-plotly.js"

export default function Chart() {
    const plotRef = useRef(null)

    useEffect(() => {
        const socket = new WebSocket("ws://localhost:8000/connect")

        socket.onmessage = (event) => {
            const newPoint = JSON.parse(event.data)

            if (plotRef.current) {
                Plot.extendTraces(plotRef.current, {
                    x: [[newPoint.time]],
                    y: [[newPoint.value]]
                }, [0], 100)
            }
        }
        return () => socket.close()
    }, [])

    return (
        <div className="Chart">
            <h1>Chart</h1>

            <Plot
                data={[
                    {
                        x:[],
                        y:[],
                        type: "scatter",
                        mode: "lines",
                        line: { color: "blue"}
                }]}
                layout={{
                    title: "Real-Time-Plotly-Chart",
                    xaxis: { title: "Time"},
                    yaxis: { title: "Values"}
                }}
                useResizeHandler
                style={{ with: "500px", height: "500px"}}
                ref={plotRef}
            />
        </div>
    )
} 