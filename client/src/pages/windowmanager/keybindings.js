import useSearchZustand from "../../context/SearchZustand"
import useWindowUiZustand from "../../context/WindowUiZustand"

const {
    resetSearchInput
} = useSearchZustand.getState()

const {
    setActiveDesktop,
    setActiveSearchBar,
    setActiveWindow,
    setDesktop,
    setWindowColumn,
    setWindowFullscreen,
    setWindowRow,
} = useWindowUiZustand.getState()

const keyMAP = {
    "1": ActiveDesktop,
    "2": ActiveDesktop,
    "3": ActiveDesktop,
    "4": ActiveDesktop,
    "5": ActiveDesktop,
    "Shift+ArrowRight": ActiveDesktopRight,
    "Shift+ArrowLeft": ActiveDesktopLeft,
    "ArrowUp": ActiveWindowUp,
    "ArrowDown": ActiveWindowDown,
    "ArrowRight": ActiveWindowRight,
    "ArrowLeft": ActiveWindowLeft,
    "s": SearchOpen,
    "Escape": SearchClose,
    "f": WindowFullscreen,
    "e": WindowColumnAdd,
    "d": WindowColumnRemove,
    "w": WindowRowAdd,
    "a": WindowRowRemove,
}

export default function HandleKeyDown(e) {
    const tag = e.target.tagName.toLowerCase()
    const isTyping = tag === "input" || tag === "textarea" || e.target.isContendEditable
    if (isTyping && e.key !== "Escape") return

    const keyCombination = [
        e.altKey ? "Alt" : "",
        e.ctrlKey ? "Ctrl" : "",
        e.shiftKey ? "Shift" : "",
        e.key
    ].filter(Boolean).join("+")

    const handler = keyMAP[keyCombination]
    if (handler) {
        handler(e)
    }
}

function ActiveDesktop(e) {
    const {desktopRef} = useWindowUiZustand.getState()
    const id = parseInt(e.key)
    desktopRef.current[id - 1]?.focus()
    setDesktop(id)
    setActiveDesktop(id)    
}

function ActiveDesktopRight(e) {
    const {activeDesktop, desktopRef} = useWindowUiZustand.getState()
    desktopRef.current[activeDesktop+1]?.focus()
    setDesktop(Math.min(activeDesktop+1, 5))
    setActiveDesktop((prev) => Math.min(prev, 5))
}

function ActiveDesktopLeft(e) {
    const {activeDesktop, desktopRef} = useWindowUiZustand.getState()
    desktopRef.current[activeDesktop+1]?.focus()
    setDesktop(Math.max(activeDesktop-1, 1))
    setActiveDesktop((prev) => Math.max(prev, 1))
}

function ActiveWindowUp(e) {
    const {windowColumn, windowCount} = useWindowUiZustand.getState()
    setActiveWindow((prev) => {
        const next = prev-windowColumn
        return next < 1 ? windowCount+next : next
    })
}

function ActiveWindowDown(e) {
    const {windowColumn, windowCount} = useWindowUiZustand.getState()
    setActiveWindow((prev) => {
        const next = prev+windowColumn
        return next > windowCount ? next-windowCount : next
    })
}

function ActiveWindowRight(e) {
    const {windowCount} = useWindowUiZustand.getState()
    setActiveWindow((prev) => {
        const next = prev+1
        return next > windowCount ? 1 : next
    })
}

function ActiveWindowLeft(e) {
    const {windowCount} = useWindowUiZustand.getState()
    setActiveWindow((prev) => {
        const next = prev-1
        return next < 1 ? windowCount : next
    })
}

function SearchOpen(e) {
    const {activeSearchBar} = useWindowUiZustand.getState()
    e.preventDefault()
    resetSearchInput()
    setActiveSearchBar(activeSearchBar === false ? true : false)
}

function SearchClose(e) {
    setActiveSearchBar(false)
    e.target.blur()
}

function WindowFullscreen(e) {
    const {windowFullscreen, activeWindow} = useWindowUiZustand.getState()
    setWindowFullscreen(windowFullscreen === activeWindow ? null : activeWindow)
}

function WindowColumnAdd(e) {
    setWindowColumn((prev) => Math.min(prev+1, 4))
}

function WindowColumnRemove(e) {
    setWindowColumn((prev) => Math.max(prev-1, 1))
}

function WindowRowAdd(e) {
    setWindowRow((prev) => Math.min(prev+1, 4))
}

function WindowRowRemove(e) {
    setWindowRow((prev) => Math.max(prev-1, 1))
}

