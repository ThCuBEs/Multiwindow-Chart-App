import useEPSTrend from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function EPSTrend(symbol) {
    const data = useEPSTrend(symbol)

    return (
        <div className="component" id="eps_trend">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}