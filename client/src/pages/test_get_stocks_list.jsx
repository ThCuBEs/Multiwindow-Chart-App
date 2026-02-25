import React, { useEffect, useState } from "react"


export default function Download_stocks_list() {

    // Download data with button click and store it in the db
    const [responseData, setResponseData] = useState(null)
    const [error, setError] = useState(null)
    
    const fetchDatafromDjango = async ()=> {
        try {
            const response = await fetch('http://localhost:8000/api/get_stocks_list')
            const data = await response.json()
            console.log("Response: ", data)
            setResponseData(data)
        }
        catch (error) {
            console.log("Error: ", error)
            setError(error)
        }
    }

    // Fetch Data from db and display it on react with button click

    const getdatalist = async () => {
        try {
            const response = await fetch('http://localhost:8000/api/get_data_list')
            const data = await response.json()
            console.log("Response: ", data)
            setResponseData(data)
        }
        catch (error) {
            console.log("Error: ", error)
            setError(error)
        }
    }

    return (
        <div>
            <h1>Load List to db</h1>
            <br />
            <br />
            <button onClick={fetchDatafromDjango}>download list</button>
            <br />
            <br />
            {responseData && (
                <div>
                    <span>Response: </span><br />
                    <span>Status: {responseData.status}</span><br />
                    <span>Message: {responseData.message}</span><br />
                    <span>Serializer message:</span>
                </div>
            )}
            {error && (
                <div>
                    <span>Error fetching: {JSON.stringify(error)}</span>
                </div>
            )}

            <h1>Fetch Data from db</h1>
            <br />
            <br />
            <button onClick={getdatalist}>get list data</button>

            {`<div>
                {responseData && (
                    <div>
                        {responseData.data.map(item => (
                            <div id={item.id}>
                                <span>symbol: {item.symbol}</span><br />
                                <span>name: {item.name}</span><br />
                                <span>country: {item.country}</span><br /><br />
                            </div>
                            
                        ))}
                        <span>Respnse: </span><br />
                        <span>{JSON.stringify(responseData.data, null, 2)}</span>
                    </div>
                )}                
            </div>`}
        </div>
    )
}

