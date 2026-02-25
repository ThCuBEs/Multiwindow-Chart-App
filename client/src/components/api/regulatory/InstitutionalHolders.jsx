import useInstitutionalHolders from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function InstitutionalHolders(symbol) {
    const data = useInstitutionalHolders(symbol)

    return (
        <div className="component" id="institutional_holders">
            <h1>JSON Viewer</h1>
            <RenderJson data={data} />        
        </div>
    )
}