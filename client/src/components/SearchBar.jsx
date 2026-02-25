import { useCallback, useEffect, useRef } from "react"
import { debounce } from "lodash"
import SimpleBar from "simplebar-react"
import "simplebar-react/dist/simplebar.min.css"
import useSearchZustand from "../context/SearchZustand"


export default function SearchBar() {
    const {
        assetType, 
        symbol, 
        name, 
        currencyGroup,  
        currencyBase, 
        setComponent,

        setSymbolData,

        query, setQuery,
        selector, setSelector,
        results, setResults

    } = useSearchZustand()

    const controllerRef = useRef(null)
    const inputRef = useRef(null)
    const {searchCache} = useSearchZustand.getState()

    const selectorList = ["all", "stock", "forex", "crypto", "funds", "bonds", "etfs", "commodities"]
    const componentList = [{
        'stock':["chart", "dividends", "analysis"],
        'forex':["chart",],
        'crypto':["chart",],
        'funds':["chart", "alldata", "performance", "risk", "ratings", "composition", "purchase info", "sustainability"],
        'bonds':["chart",],
        'etfs':["chart", "alldata", "performance", "risk", "composition"],
        'commodities':["chart",],
    }]

    useEffect(() => {
        inputRef.current?.focus()
    }, [])

    useEffect(() => {
        const CACHE_EXPIRATION_MS = 5 * 60 * 1000
        const purgeExpiredCache = () => {
            for (const [key, value] of searchCache.entries()) {
                if (Date.now() - value.timestamp> CACHE_EXPIRATION_MS) {
                    searchCache.current.delete(key)
        }}}
        const interval = setInterval(purgeExpiredCache, CACHE_EXPIRATION_MS)
        return () => clearInterval(interval)
    
        //eslint-disable-next-line
    }, [])

    const fetchResults = async (q, s) => {
        const cacheKey =  `${q}::${s}`
        //console.log("fetch: q: ", q, " s: ", s)
        if (q.trim() === "") {
            setResults([])
            return
        }

        if (searchCache.has(cacheKey)) {
            const cached = searchCache.get(cacheKey)
            setResults(cached.data)
            
            searchCache.delete(cacheKey)
            searchCache.set(cacheKey, cached)
            return
        }

        if (controllerRef.current) {
            controllerRef.current.abort()
        }

        controllerRef.current = new AbortController()
        
        try {
            const response = await fetch(`http://localhost:8000/api/search/?q=${q}&s=${s}`, 
                { signal: controllerRef.current.signal}
            )

            if (!response.ok) throw new Error("Failed to fetch")
            const data = await response.json()
            const now = Date.now()

            searchCache.set(cacheKey, {data, timestamp:now})

            const CACHE_LIMIT = 50
            
            if (searchCache.size > CACHE_LIMIT) {
                const oldestKey = searchCache.keys().next().value
                searchCache.delete(oldestKey)
            }
            
            //console.log("search cache: ",searchCache)

            setResults(data)
            
        } catch (err) {
            if (err.name === "AbortError") {
            
            } else {
                console.error("Fetch failed: ", err)
            }
            
        }
    }

    //eslint-disable-next-line
    const debouncedSearch = useCallback(debounce(fetchResults, 100), [results])
    
    const handleChange = (e) => {
        const value = e.target.value
        setQuery(value)
        debouncedSearch(value, selector)
    }
    
    return (
        <div className="search">
            <div className="search-box">
                {! symbol ? (
                    <div className="search-symbol">
                        <div className="search-selectors">
                            {selectorList.map((item, idx) => (
                                <span
                                    className={`search-selector ${ selector === item ? "active" : ""}`} 
                                    id={`selector-${item}`}
                                    key={`search-selector-${idx}`}
                                    onClick={() => {setSelector(item); debouncedSearch(query, item)}}
                                >
                                    {item}
                                </span>
                            ))}
                        </div>
    
                        <div className="search-field">
                            <input 
                                type="text"
                                ref={inputRef}
                                value={query}
                                onChange={handleChange}
                                placeholder="Search by Symbol, Name, ISIN ..." 
                            />
                        </div>
                    
                        <div className="search-results">
                            <SimpleBar style={{ maxHeight: "70vh"}}>
                                <div className="search-item-container">
                                    {results.map((item, idx) => (
                                        <div className="search-item" 
                                            key={`search-result-${idx}`}
                                            onClick={() => setSymbolData(item)}
                                            >
                                            <strong>{item.symbol}</strong>
                                            {item.name && <span> |      {item.name}</span>}
                                            {item.currency_group && <span>: {item.currency_group}</span>}
                                            {item.currency_base && <span>: {item.currency_base}</span>}
                                            {item.type && <span> | {item.type}</span>}
                                            {item.isin && (<><br /> <span>Isin: {item.isin}</span></> )}
                                            {item.exchange && <span> | Exchange: {item.exchange}</span>}
                                        </div>
                                    ))}                     
                                </div>
                            </SimpleBar>
                        </div>
                    </div>
                ):(
                    <div className="components">
                        <div className="symbol-data">
                            <strong>{symbol}</strong>
                            {name && <span> |      {name}</span>}
                            {currencyGroup && <span>: {currencyGroup}</span>}
                            {currencyBase && <span>: {currencyBase}</span>}
                        </div>

                        <div className="component-field">
                            <input 
                                type="text"
                                ref={inputRef}
                                value={query}
                                onChange={handleChange}
                                placeholder="Search by Symbol, Name, ISIN ..." 
                            />
                        </div>

                        <div className="component-results">
                            {componentList[0][assetType].map((item, idx) => (
                                <div className={`component-item ${item}`} key={`component-${idx}`} onClick={() => setComponent(item)}>
                                    <span>{item}</span>
                                </div>
                            ))}
                        </div>
                        
                    </div>
                )}  
            </div>
        </div>
    )
}
