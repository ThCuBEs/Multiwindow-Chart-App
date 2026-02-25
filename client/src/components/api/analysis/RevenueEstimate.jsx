import useRevenueEstimate from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"
export default function RevenueEstimate(symbol) {
    const data = useRevenueEstimate(symbol)

    return (
        <div className="component" id="balance_sheet_conslidated">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}