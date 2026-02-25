import useETFsPerformance from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function ETFsPerformance() {
    const data = useETFsPerformance(symbol)
    
    return (
        <div className="component" id="etfs_performance">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}