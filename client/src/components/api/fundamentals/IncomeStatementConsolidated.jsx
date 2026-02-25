import useIncomeStatementConsolidated from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function IncomeStatementConsolidated(symbol) {
    const data = useIncomeStatementConsolidated(symbol)

    return (
        <div className="component" id="income_statement_consolidated">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}