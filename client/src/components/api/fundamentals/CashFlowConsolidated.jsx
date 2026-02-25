import useCashFlowConsolidated from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function CashFlowConsolidated() {
    const {cash_flow} = data
    return (
        <div className="component" id="cash_flow_consolidated">
            <h2>Cash Flow Consolidated Component</h2>
            <RenderJson data={cash_flow} />        
        </div>
    );
};