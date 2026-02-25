import useEdgarFillingsArchive from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function EdgarFillingsArchive(symbol) {
    const data = useEdgarFillingsArchive(symbol)

    return (
        <div className="component" id="edgar_fillings_archive">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}