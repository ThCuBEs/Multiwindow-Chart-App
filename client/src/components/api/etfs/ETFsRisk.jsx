import useETFsRisk from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function ETFsPerformance(symbol) {
    const data = useETFsRisk(symbol)
    
    return (
        <div className="component" id="etfs_risk">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}
