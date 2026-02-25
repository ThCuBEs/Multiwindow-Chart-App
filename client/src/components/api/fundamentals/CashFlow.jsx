import useCashFlow from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function CashFlow(symbol) {
    const data = useCashFlow(symbol)

    return (
        <div className="component" id="cash_flow">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}