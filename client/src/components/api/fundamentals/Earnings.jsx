import useEarnings from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function Earnings(symbol, lang) {
    const data = useEarnings(symbol)
    const {earnings} = data
    
    return (
        <div className="component" id="earnings">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}
