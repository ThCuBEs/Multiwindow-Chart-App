import useETFsComposition from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function ETFsComposition(symbol) {
    const data = useETFsComposition(symbol)
    
    return (
        <div className="component" id="etfs_composition">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}