import { useEffect, useMemo, useState } from "react"

import useSearchZustand from "../../context/SearchZustand"
import useWindowContentZustand from "../../context/WindowContentZustand"
import useWindowUiZustand from "../../context/WindowUiZustand"

import SearchBar from "../../components/SearchBar"
import Chart from "../../components/api/chart/Timeseries-Charts"

import HandleKeyDown from "./keybindings"

import useWebsocket from "../../hooks/useWebsocket"


export default function WindowManager() {
    const {
        component, setComponent,
        symbol, setSymbol,
        exchange,
        assetId,
        assetType,
        setActiveWindowNumber,
        } = useSearchZustand()

    const {
        activeDesktop, setActiveDesktop,
        activeSearchBar, setActiveSearchBar,
        activeWindow, setActiveWindow,
        setDesktop,
        windowColumn, 
        windowCount, setWindowCount,
        windowFullscreen, 
        windowRow,

        desktopRef,
        windowRef
        } = useWindowUiZustand()

    const windowContent = useWindowContentZustand((state) => state.windowContent)

    const gridStyle = {
        display: "grid",
        width: "100%",
        height: "100%",
        gap: "2px",
        gridTemplateColumns:`repeat(${windowColumn}, 1fr)`,
        gridTemplateRows:`repeat(${windowRow}, 1fr)`
    }

    //Active Window Number
    useEffect(() => {
        setActiveWindowNumber(activeWindow+(activeDesktop-1)*16)
        //eslint-disable-next-line
    }, [activeDesktop, activeWindow])


    //Websocket
    const {ws_subscribe, ws_unsubscribe} = useWebsocket()

    // Clock
    const [time, setTime ] = useState(new Date())

    useEffect(() => {
        const interval = setInterval(() => {
            setTime(new Date())
        }, 1000)

        return () => clearInterval(interval)
    }, [])

    const formattedTime = time.toLocaleTimeString()

    // Handle Key Down
    useEffect(() => {
        window.addEventListener("keydown", HandleKeyDown)
        return () => {
            window.removeEventListener("keydown", HandleKeyDown)
        }
    }, [])

    // Update Window Count
    useEffect(() => {
            setWindowCount(windowRow * windowColumn)
        }, [setWindowCount, windowRow, windowColumn, windowCount])

    // Update Active Window
    useEffect(() => {
        if (windowCount < activeWindow) {
            setActiveWindow(windowCount)
        }
        
    }, [setActiveWindow, windowCount, activeWindow])

    // Handle Search Result
    const updateWindowContent = useWindowContentZustand((state) => state.updateWindowContent) 
    useEffect(() => {
        if (component !== null) {
            //console.log("Component: ", component)
            console.log("window Content: ", windowContent)
            //console.log("Content Number: ", (activeWindow-1+(activeDesktop-1)*16))
            const currentContent = windowContent[activeWindow-1+(activeDesktop-1)*16] 
            //console.log("current Content: ", currentContent)
            if (currentContent["component"] === "chart") {
                ws_unsubscribe(currentContent["symbol"], currentContent["exchange"])
            }
            
            if (component ==="chart") {
                ws_subscribe(symbol, exchange)
                console.log("subscribe to: ", symbol, " ", exchange)
            }

            let groupname
            if (exchange) {
                groupname = symbol + "-" + exchange
            } else {
                groupname = symbol
            }
                
            updateWindowContent(activeWindow-1+(activeDesktop-1)*16, {
                component: component,
                asset_id: assetId,
                asset_type: assetType,
                groupname: groupname,
                symbol: symbol,
                exchange: exchange,
                data: {}
            })
            setActiveSearchBar(false)
            setComponent(null)
            setSymbol(null)
        }
    //eslint-disable-next-line
    }, [component])

    //Render Component
    function renderComponent(contentNumber) {
        //console.log("render component:", windowContent[contentNumber].component)
        switch (windowContent[contentNumber].component) {
            case "chart":
                return (
                    <Chart contentNumber={contentNumber}/>
                )
            case "dividends":
                return (
                    <div className="component-dividends">
                        <p>component dividends</p>
                    </div>
                )
            case "analysis":
                return (
                    <div className="components-analysis">
                        <p>component analysis</p>
                    </div>
                )
            default:
                return (
                    <div className="failed-component"> 
                        <p>unknown component</p>
                        <p>Window Content: {windowContent[contentNumber].component}</p>
                    </div>
                )
        }
    }

    const renderAllComponents = useMemo(() => {
        // console.log("render all components with content: ", windowContent)
        return Array.from({ length: windowCount}, (_, i) => (
            <div    className={`window ${activeWindow === i+1 ? "active": ""} ${windowFullscreen === i+1 ? "fullscreen": ""}`}
                    key={`window-${i+1}`}
                    id={`window-${i+1}`}
                    ref={(element) => (windowRef.current[i] = element)}
                    onClick={() => {
                        if (activeWindow === i+1) {
                            setActiveWindow(null)
                            windowRef.current[i]?.blur()
                        } else {
                            setActiveWindow(i+1)
                            windowRef.current[i]?.focus()
                        }
                    }}
            >
                {! windowContent[i+(activeDesktop-1)*16]?.component ? (
                    <p>Window {i+1}</p>
                ) : (
                    <div className="render-component">
                        {renderComponent((i + (activeDesktop-1)*16))}
                        <p>{windowContent[i+(activeDesktop-1)*16].symbol}</p>
                        <p>{windowContent[i+(activeDesktop-1)*16].component}</p>
                    </div>
                )}
            </div>
        ))
    //eslint-disable-next-line
    }, [activeDesktop, activeWindow, windowContent, windowCount, windowFullscreen])
    

    return (
        <div className="windowmanager">
            <div className="top-bar">
                <div className="time">
                    <span>{formattedTime}</span>
                </div>
                <div className="desktop">
                    {Array.from({length: 5}, (_, i) => (
                        <span   className={`desktop-number ${activeDesktop === i+1 ? "active": ""}`}
                                key={`desktop-${i+1}`}
                                id={`deskop-${i+1}`}
                                ref={(element) => (desktopRef.current[i] = element)}
                                onClick={() => {
                                    desktopRef.current[i]?.focus()
                                    setDesktop(i+1)
                                    setActiveDesktop(i+1)
                                }}
                        >[{i+1}]</span>
                    ))}
                </div>
            </div>
                
            { activeSearchBar === true ? <SearchBar/> : null}

            <div className="windows" style={gridStyle}>
                {renderAllComponents}
            </div>    
        </div>        
)}
