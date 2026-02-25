import useMFsSustainability from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function MFsSustainability(symbol) {
    const data = useMFsSustainability(symbol)

    return (
        <div className="component" id="mfs_sustainability">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}