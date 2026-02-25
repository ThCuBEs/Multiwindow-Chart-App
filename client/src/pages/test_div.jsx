import React, { useEffect, useState, useRef } from "react";

export default function WindowManager() {
    const [windowCount, setWindowCount] = useState(1)
    const [activeWindow, setActiveWindow] = useState(null)

    const windowRefs = useRef([])

    const getContainerClasses = () => {
        if (windowCount === 1) return "fullscreen"
        if (windowCount === 2) return "grid-2"
        if (windowCount === 3) return "grid-3"
        if (windowCount === 4) return "grid-4"
        return ""
    }

    useEffect(() => {
        const handleKeyDown = (e) => {
            if (e.key === "w") {
                setWindowCount((prev) => Math.min(prev+1, 4))
            } else if (e.key === "s") {
                setWindowCount((prev) => Math.max(prev-1, 1))
            } else if (["1", "2", "3", "4"].includes(e.key)) {
                const id = parseInt(e.key)
                console.log("Windowcount: ",windowCount)
                console.log("key pressed: ",parseInt(e.key)) 
                if (id <= windowCount) {
                    setActiveWindow(id)
                    windowRefs.current[id - 1]?.focus()
                }
            }
        }

        window.addEventListener("keydown", handleKeyDown)
        return () => {
            window.removeEventListener("keydown", handleKeyDown)
        }
    }, [windowCount])

    return (
        <div className="windowmanager">
            <div className={getContainerClasses()}>
                {Array.from({ length: windowCount}, (_, i) => (
                    <div    className={`window ${activeWindow === i+1 ? "active": ""}`} 
                            id={i+1}
                            ref={(el) => (windowRefs.current[i] = el)}
                            tabIndex={0}
                            onClick={() => {
                                setActiveWindow(i+1)
                                windowRefs.current[i]?.focus()
                            }}
                    >

                        Window {i+1}
                    </div>
                ))}
            </div>
            
        </div>
)}