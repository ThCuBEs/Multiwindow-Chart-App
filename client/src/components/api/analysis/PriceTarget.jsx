import usePriceTarget from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function PriceTarget(symbol) {
    const data = usePriceTarget(symbol)

    return (
        <div className="component" id="price_target">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}