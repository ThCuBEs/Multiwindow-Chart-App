import {create} from "zustand"

const initialWindowContentZustand = (
    Array.from({length: 80}, () => ({
        component: null,
        asset_id: null,
        asset_type: null,
        groupname: null,
        symbol: null,
        exchange: null,
        data: {},
        task_id: 1,
        chart_type: "line",
        chart_interval: "1h",
        chart_period: "1d"
    }))
)


const useWindowContentZustand = create((set) => ({
    windowContent : initialWindowContentZustand,
    
    updateWindowContent: (index, newData) => 
        set((state) => {
            const copy = [...state.windowContent]
            copy[index] = {...copy[index], ...newData}
            //console.log("⚡ after Update: ", copy)
            return {windowContent : copy}
        }),
        
    appendWindowContent: (index, timeKey, newData) => 
        set((state) => {
            const copy = [...state.windowContent]
            const targetItem = copy[index]

            const existingData = targetItem.data?.[timeKey] || []
            const updatedDataArray = [
                ...existingData,
                ...(Array.isArray(newData) ? newData : [newData])
            ]

            copy[index] = {
                ...targetItem,
                data: {
                    ...targetItem.data,
                    [timeKey]: updatedDataArray
                }
            }
            
            //console.log("⚡ after Append: ", copy)
            
            return {windowContent : copy}
        }),

    appendLiveWindowContent: (index, timeKey, newData) => 
        set((state) => {
            const copy = [...state.windowContent]
            const targetItem = copy[index]

            const existingData = targetItem.data?.[timeKey] || []
            const updatedDataArray = [
                ...existingData,
                ...(Array.isArray(newData) ? newData : [newData])
            ]

            copy[index] = {
                ...targetItem,
                data: {
                    ...targetItem.data,
                    [timeKey]: updatedDataArray
                }
            }

            return {windowContent : copy}
        })
}))

export default useWindowContentZustand