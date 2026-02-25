import useAnalystRatingsUs from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function AnalysRatingsUs(symbol) {
    const data = useAnalystRatingsUs(symbol) 
 
    return (
        <div className="component" id="analyst_ratings_us">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}