import useBalanceSheetConsolidated from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../util/RenderJson"

export default function BalanceSheetConsolidated(symbol) {
    const data = useBalanceSheetConsolidated(symbol)
    
        return (
        <div className="component" id="balance_sheet_conslidated">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}