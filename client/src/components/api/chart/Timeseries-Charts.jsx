import Plot from "react-plotly.js";
import React, { useEffect, useMemo, useState } from "react";
import useSearchZustand from "../../../context/SearchZustand";
import useWindowContentZustand from "../../../context/WindowContentZustand"
import useWindowUiZustand from "../../../context/WindowUiZustand"

export default React.memo(Chart)

function Chart({contentNumber}) {
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState("")

    const {websocketId} = useSearchZustand()
    const windowContent = useWindowContentZustand((state) => state.windowContent)

    const content = useMemo(() => ({
        ...windowContent[contentNumber]
    }), [windowContent, contentNumber])
    
    const updateWindowContent = useWindowContentZustand((state) => state.updateWindowContent)
    const windowFullscreen = useWindowUiZustand((state) => state.windowFullscreen)
    const windowCount = useWindowUiZustand((state) => state.windowCount)

    useEffect(() => {
        //console.log("current chart windowcontent useeffect something changed lol :) : ", windowContent[contentNumber])
        // console.log("current windowcontent number lol: ", contentNumber)
        setLoading(false)
        //eslint-disable-next-line
    }, [windowContent[contentNumber].data])


    useEffect(() => {
        if (Object.keys(content.data).length === 0) {
            setLoading(true)
            const params = new URLSearchParams({
                websocket_id: websocketId,
                window_number: contentNumber,
                asset_id: content.asset_id,
                asset_type: content.asset_type,
                symbol: content.symbol,
                exchange: content.exchange,
                task_id: content.task_id,
                chart_type: content.chart_type,
                chart_interval: content.chart_interval,
            })
    
            fetch(`http://localhost:8000/api/chart-data/?${params.toString()}`)
                .then((res) => {
                    return res.json()
                })
                .then((json) => {
                    const message = json.message
                    updateWindowContent(contentNumber, {task_id : message.task_id})
                    
                    //console.log("http response json: ", message)
                })
                .catch(err => {
                    console.error(err)
                    setError("Failed to fetch data")
                })
        }
    // eslint-disable-next-line
    }, [content.chart_type, content.chart_interval, content.symbol])

    useEffect(() => {
        renderChart()
        console.log("rendering chart for: ", windowContent[contentNumber].chart_type)
        
    // eslint-disable-next-line
    }, [windowFullscreen, windowCount, windowContent[contentNumber].chart_type])

    if (error) return <div>Error: {error}</div>

    function renderChart() {
        if (!content || Object.keys(content.data).length === 0) return
        const contentData = content.data[content.chart_interval]

        switch (content.chart_type) {
            case "line":
                return (
                    <div className="chart-type line-chart">
                        <Plot
                            className="chart-plot line-plot"
                            data={[{
                                x: contentData.map(d => d.datetime),
                                y: contentData.map(d => d.open), 
                                type: "scatter",
                                mode: "lines+marker",
                                marker: {color: "blue"}
                            }]}
                            layout={{
                                title: "Line Chart",
                                autosize: true,
                                margin: { l: 5, r: 10, t: 5, b: 10},
                                xaxis: { automargin: true },
                                yaxis: { automargin: true }
                            }}
                            useResizeHandler={true}
                        />
                    </div>
                )
            case "bar":
                console.log("render bar chart")
                return (
                    <div className="chart-type bar-chart">
                        <Plot
                            className="chart-plot bar-plot"
                            data={[{
                                x: contentData.map(d => d.datetime),
                                y: contentData.map(d => d.open),
                                type: "bar"
                            }]}
                            layout={{
                                title: "Bar Chart",
                                autosize: true,
                                margin: { l: 5, r: 10, t: 5, b: 5},
                                xaxis: { automargin: true },
                                yaxis: { automargin: true }
                            }}
                            useResizeHandler={true}
                        />
                    </div>
                )
            case "candlestick":
                return (
                    <div className="chart-type candlestick-chart">
                        <Plot 
                            className="chart-plot candlestick-plot"
                            data={[{
                                type: "candlestick",
                                x: contentData.map(d => d.datetime),
                                open: contentData.map(d => d.open),
                                high: contentData.map(d => d.high), 
                                low: contentData.map(d => d.low),
                                close: contentData.map(d => d.close)
                            }]}
                            layout={{ 
                                title: "Candlestick Chart",
                                autosize: true,
                                dragmode: "pan",
                                margin: { l: 5, r: 10, t: 5, b: 5},
                                xaxis: { 
                                    automargin: true,
                                    rangebreaks: [
                                        { bounds: ['sat', 'mon']}
                                    ],
                                    rangeslider: { 
                                        visible: false
                                    }
                                },
                                yaxis: { 
                                    automargin: true,
                                    fixedrange: false 
                                }
                            }}
                            config={{
                                scrollZoom: true,
                                responsive: true
                            }}
                            useResizeHandler={true}
                        />
                    </div>
                )
            case "waterfall":
                return (
                    <div className="chart-type waterfall-chart">
                        <Plot
                            className="chart-plot waterfall-plot"
                            data={[{
                                type: "wate:rfall",
                                x: contentData.map(d => d.datetime),
                                y: contentData.map(d => d.open),
                                measure: contentData.map(d => d.measure)                                
                            }]}
                            layout={{
                                title: "Waterfall Chart",
                                autosize: true,
                                margin: { l: 5, r: 10, t: 5, b: 5},
                                xaxis: { automargin: true },
                                yaxis: { automargin: true }
                            }}
                            useResizeHandler={true}
                        />
                    </div>
                )
            case "ohlc":
                return (
                    <div className="chart-type ohlc-chart">
                        <Plot
                            className="chart-plot ohlc-plot"
                            data={[{
                                type: "ohlc",
                                x: contentData.map(d => d.datetime),
                                open: contentData.map(d => d.open),
                                high: contentData.map(d => d.high),
                                low: contentData.map(d => d.low),
                                close: contentData.map(d => d.close),
                            }]}
                            layout={{
                                title: "OHLC Chart",
                                autosize: true,
                                margin: { l: 5, r: 10, t: 5, b: 5},
                                xaxis: { automargin: true },
                                yaxis: { automargin: true }
                            }}
                            useResizeHandler={true}
                        />
                    </div>
                )
            default:
                return null 
        }
    }

    function chartTypeDropdown() {


        return (
            <div className="chart-dropdown">
                <label htmlFor="chart-select">Select Chart Type:</label>
                <select
                    className="chart-select"
                    id="chart-select"
                    value={content?.chart_type || "line"}
                    onChange={(e) => updateWindowContent(contentNumber, {chart_type:e.target.value})}
                >
                    <option value="line">Line</option>
                    <option value="bar">Bar</option>
                    <option value="candlestick">Candlestick</option>
                    <option value="waterfall">Waterfall</option>
                    <option value="ohlc">OHLC</option>
                </select>
            </div>
        )
    }

    function chartIntervalDropdown () {

        return (
            <div className="chart-interval-dropdown">
                <label htmlFor="chart-interval">Select Chart Interval:</label>
                <select 
                    className="chart-interval"
                    id="chart-interval"
                    value={content?.chart_interval || "1min"}
                    onChange={(e) => updateWindowContent(contentNumber, {chart_interval : e.target.value})}
                >
                    <optgroup label="seconds">
                        <option value="1sec">1 second</option>
                        <option value="5sec">5 seconds</option>
                        <option value="10sec">10 seconds</option>
                        <option value="30sec">30 seconds</option>
                    </optgroup>
                    <optgroup label="minutes">
                        <option value="1min">1 min</option>
                        <option value="5min">5 min</option>
                        <option value="15min">15 min</option>
                        <option value="30min">30 min</option>
                        <option value="45min">45 min</option>
                    </optgroup>
                    <optgroup label="short term">
                        <option value="1h">1 hour</option>
                        <option value="1day">Intraday</option>
                        <option value="1week">1 week</option>
                        <option value="1month">1 month</option>
                    </optgroup>
                    <optgroup label="long term">
                        <option value="3months">3 months</option>
                        <option value="6months">6 months</option>
                        <option value="1year">1 year</option>
                        <option value="3years">3 years</option>
                        <option value="5years">5 years</option>
                        <option value="all">all</option>
                    </optgroup>
                    <optgroup label="ticks">
                        <option value="1tick">1 tick</option>
                        <option value="10ticks">10 ticks</option>
                        <option value="100ticks">100 ticks</option>
                        <option value="1000ticks">1000 ticks</option>
                    </optgroup>
                </select>
            </div>
        )
    }

    function chartPeriodButton() {
        const changeChartPeriod = (e) => {
            updateWindowContent(contentNumber, {chart_period : e})
        }

        return (
            <div className="chart-period-dropdown">
                <button className="chart-period-button" value="1d" onClick={(e) => changeChartPeriod(e.target.value)}>1T</button>
                <button className="chart-period-button" value="5d" onClick={(e) => changeChartPeriod(e.target.value)}>5T</button>
                <button className="chart-period-button" value="1m" onClick={(e) => changeChartPeriod(e.target.value)}>1M</button>
                <button className="chart-period-button" value="3m" onClick={(e) => changeChartPeriod(e.target.value)}>3M</button>
                <button className="chart-period-button" value="6m" onClick={(e) => changeChartPeriod(e.target.value)}>6M</button>
                <button className="chart-period-button" value="ytd" onClick={(e) => changeChartPeriod(e.target.value)}>YTD</button>
                <button className="chart-period-button" value="1y" onClick={(e) => changeChartPeriod(e.target.value)}>1Y</button>
                <button className="chart-period-button" value="5y" onClick={(e) => changeChartPeriod(e.target.value)}>5Y</button>
                <button className="chart-period-button" value="all" onClick={(e) => changeChartPeriod(e.target.value)}>ALL</button>
            </div>
        )
    }

    return (
        <>
            { loading === true ? (
                <div className="loading-spinner">
                    <span className="spinner"></span>
                </div>
            ) : (
                <div className="chart">
                    <div className="dropdowns">
                        {chartTypeDropdown()}
                        {chartIntervalDropdown()}
                        {chartPeriodButton()}
                    </div>
                    <div className="chart-render">
                        {renderChart()}
                    </div>
                </div>
            )}
        </>
    )
}