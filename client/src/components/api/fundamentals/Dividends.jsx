import useDividends from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function Dividends(symbol) {
    const data = useDividends(symbol)
    
    return (
        <div className="component" id="dividends">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}