import useMFsComposition from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function MFsComposition(symbol) {
    const data = useMFsComposition(symbol)
    
    return (
        <div className="component" id="mfs_composition">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}