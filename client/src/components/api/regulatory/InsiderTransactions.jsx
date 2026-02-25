import useInsiderTransactions from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function InsiderTransactions(symbol) {
    const data = useInsiderTransactions(symbol)

    return (
        <div className="component" id="insider_transactions">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}