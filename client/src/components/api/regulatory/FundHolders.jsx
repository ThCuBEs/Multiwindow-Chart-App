import useFundHolders from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function FundHolders(symbol) {
    const data = useFundHolders(symbol)

    return (
        <div className="component" id="fund_holders">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}