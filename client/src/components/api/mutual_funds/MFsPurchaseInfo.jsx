import useMFsPurchaseInfo from "../../../hooks/api/useBaseApiHooks"
import RenderJason from "../../../utils/RenderJson"

export default function MFsPurchaseInfo(symbol) {
    const data = useMFsPurchaseInfo(symbol)

    return (
        <div className="component" id="mfs_purchase_info">
            <h1>JSON Viewer</h1>
            <RenderJason data={data} />        
        </div>
    )
}