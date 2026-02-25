import useRecommendations from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function Recommendations() {
    const data = useRecommendations(symbol)

    return (
        <div className="component" id="recommendations">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}