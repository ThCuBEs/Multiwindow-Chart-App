const RenderJson = ({ data, path = [] }) => {
    if (Array.isArray(data)) {
        return (
            <div className="container array">
                {data.map((item, index) => (
                    <div className={`index=${index}`}>
                        <RenderJson data={item} path={[...path, index]} />
                    </div>
                ))}
            </div>
        )
    } else if (data !== null && typeof data === 'object') {
        return (
            <div className="container object">
                {Object.entries(data).map(([key, value]) => (
                    <div id={key}>
                        <span className="label">{key}: </span>
                        {typeof value === 'object' ? (
                            <RenderJson data={value} path={[...path, key]} />
                        ) : (
                            <span className="value">{String(value)}</span>
                        )}
                    </div>
                ))}
            </div>
        )
    } else {
        return <span className="value">{String(data)}</span>
    }
}