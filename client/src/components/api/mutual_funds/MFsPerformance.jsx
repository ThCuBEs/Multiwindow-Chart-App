import useMFsPerformance from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function MFsPerformance(symbol) {
    const data = useMFsPerformance(symbol)

    return (
        <div className="component" id="mfs_performance">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}