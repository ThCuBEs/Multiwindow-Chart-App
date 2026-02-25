import useAnalystRatingsLight from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"


export default function AnalystRatingsLight(symbol) {
    const data = useAnalystRatingsLight(symbol)
    const {ratings} = data

    return (
        <div className="component" id="analyst_ratings_light">
            <h1>JSON Viewer</h1>
            <RenderJson data={ratings} />        
        </div>
    )
}