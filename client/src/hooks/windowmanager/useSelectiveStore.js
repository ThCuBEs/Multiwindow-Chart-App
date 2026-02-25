import {useEffect} from "react"

export function createSelectiveHook(useStore) {
    return function useSelectiveStore(reactiveKeys = [], subscribeMap = {}) {
        const reactive = useStore((s) => {
            const obj = {}
            reactiveKeys.forEach((key) => {obj[key] = s[key]})
            return obj
        })

        useEffect(() => {
            const unsubscribe = Object.entries(subscribeMap).map(([key, callback]) => 
                useStore.subscribe((s) => s[key], callback)
            )

            return () => {
                unsubscribe.forEach((unsubscribe) => unsubscribe())
            }
        }, [JSON.stringify(Object.keys(subscribeMap))]) // eslint-disable-line

        return {reactive}
    }
}