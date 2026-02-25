import useGrowthEstimates from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function GrowthEstimates(symbol) {
    const data = useGrowthEstimates(symbol)

    return (
        <div className="component" id="growth_estimates">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}