import {create} from "zustand"

const makeSetter = (set, key) => (updater) =>
    set((state) => ({
        [key]:
            typeof updater === "function"
                ? updater(state[key])
                : updater
    }))

const initialWindowDesktopZustand = {
    1: {rows:1, columns: 1, windowCount: 1, activeWindow: 1, fullscreen: null},
    2: {rows:1, columns: 1, windowCount: 1, activeWindow: 1, fullscreen: null},
    3: {rows:1, columns: 1, windowCount: 1, activeWindow: 1, fullscreen: null},
    4: {rows:1, columns: 1, windowCount: 1, activeWindow: 1, fullscreen: null},
    5: {rows:1, columns: 1, windowCount: 1, activeWindow: 1, fullscreen: null}
}
    
const useWindowUiZustand = create((set, get) => ({
    desktops: initialWindowDesktopZustand, 

    activeDesktop: 1, setActiveDesktop: makeSetter(set, "activeDesktop"),
    activeSearchBar: false, setActiveSearchBar: makeSetter(set, "activeSearchBar"),
    activeWindow: 1, setActiveWindow: makeSetter(set, "activeWindow"),

    desktopRef: {current: []},
    windowRef: {current: []},

    windowColumn: 1, setWindowColumn: makeSetter(set, "windowColumn"),
    windowCount: 1, setWindowCount: makeSetter(set, "windowCount"),
    windowFullscreen: null, setWindowFullscreen: makeSetter(set, "windowFullscreen"),
    windowRow: 1, setWindowRow: makeSetter(set, "windowRow"),
    
    setDesktop: (newDesktopId) =>
        set((state) => {
        const update = {
            ...state.desktops,
            [state.activeDesktop]: {
                rows: state.windowRow,
                columns: state.windowColumn,
                windowCount: state.windowRow * state.windowColumn,
                activeWindow: state.activeWindow,
                fullscreen: state.windowFullscreen
            }
        }
        const newLayout = update[newDesktopId]
        return {
            ...state,
            desktops: update,

            activeDesktop: newDesktopId,
            activeSearchBar: false,
            activeWindow: newLayout.activeWindow,

            windowColumn: newLayout.columns,
            windowCount: newLayout.windowCount,
            windowFullscreen: newLayout.fullscreen,
            windowRow: newLayout.rows
        }
    })
}))

export default useWindowUiZustand