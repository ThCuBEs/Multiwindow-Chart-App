import useEPSRevisions from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function EPSRevisions(symbol) {
    const data = useEPSRevisions(symbol)
    
    return (
        <div className="component" id="eps_revisions">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}