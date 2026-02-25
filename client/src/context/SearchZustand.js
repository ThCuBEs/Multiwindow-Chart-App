import { create } from "zustand"

const initialSearchZustand = {
    assetId: null,
    assetType: null, 
    symbol: null,
    exchange: null,
    name: null,
    currencyGroup: null,
    currencyBase: null,
    component: null,

    query: "",
    selector: "all",
    results: []
}

const useSearchZustand = create((set) => ({
    ...initialSearchZustand,
    activeWindowNumber: 1,
    searchCache: new Map(),
    websocketId: "ws_" + crypto.randomUUID().replace(/-/g, ""),

    setSymbol: (symbol) => set({symbol}),
    setComponent: (component) => set({component}),

    setSymbolData: (item) => set({
        symbol: item.symbol,
        exchange: item.exchange,
        name: item.name,
        currencyGroup: item.currency_group,
        currencyBase: item.currencyBase,
        assetType: item.asset_type,
        assetId: item.asset_id
    }),

    setQuery: (query) => set({query}),
    setSelector: (selector) => set({selector}),
    setResults: (results) => set({results}),

    setActiveWindowNumber: (activeWindowNumber) => set({activeWindowNumber}),

    resetSearch: () => 
        set((state) => ({
            ...initialSearchZustand,
            activeWindowNumber: state.activeWindowNumber,
            searchCache: state.searchCache,
            websocketId: state.websocketId
        })),

    resetSearchInput: () => 
        set(() => ({
            query: "",
            selector: "all",
            results: []
        }))
}))

export default useSearchZustand