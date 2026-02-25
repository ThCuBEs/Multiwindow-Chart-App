import useIncomeStatement from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function InomeStatement(symbol) {
const data = useIncomeStatement(symbol)

    return (
        <div className="component" id="income_statement">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}