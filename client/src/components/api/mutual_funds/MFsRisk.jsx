import useMFsRisk from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function MFsRisk(symbol) {
    const data = useMFsRisk(symbol)

    return (
        <div className="component" id="mfs_risk">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}