import useBalanceSheet from "../../../hooks/api/useBaseApiHooks"
import RenderJson from "../../../utils/RenderJson"

export default function balance_sheet(symbol) {
    const { data, isLoading, isError, isFetching, status } = useBalanceSheet(symbol)

    if (isLoading) return <p>Loading...</p>
    if (isError) return <p>Error loading data</p>

    return (
        <div className="component" id="balance_sheet">
            {isFetching && <p>Upadating...</p>}
            <h1>Balance Sheet</h1>
            <pre>{JSON.stringify(data, null, 2)}</pre>
            <RenderJson data={data} />
        </div>
    )
}