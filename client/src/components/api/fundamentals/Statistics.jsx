import useStatistics from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function Statistics(symbol) {
    const data = useStatistics(symbol)

    return (
        <div className="component" id="statistics">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}