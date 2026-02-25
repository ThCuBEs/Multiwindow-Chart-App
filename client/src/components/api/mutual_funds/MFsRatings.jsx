import useMFsRatings from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function MFsRatings(symbol) {
    const data = useMFsRatings(symbol)

    return (
        <div className="component" id="mfs_ratings">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}