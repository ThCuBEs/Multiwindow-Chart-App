import useEarningsEstimate from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function EarningsEstimate(symbol) {
    const data = useEarningsEstimate(symbol)
    
    return (
        <div className="component" id="earnings_estimate">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}