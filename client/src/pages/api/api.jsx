import React, { useState, useRef } from "react"

const HalloButton = () => {
    const [taskId, setTaskId] = useState(null)
    const [result, setResult] = useState('')
    const [status, setStatus] = useState('')
    const pollingRef = useRef(null)

    const handleClick = async () => {
        if (pollingRef.current) {
            clearInterval(pollingRef.current)
            pollingRef.current = null
        }
        
        const res = await fetch('http://localhost:8000/api', {
            method: 'POST'
        })
    
        const data = await res.json()
        const id = data.task_id

        setTaskId(id)
        setStatus('Started')
        setResult('')

        pollForResult(id)
    }

    const pollForResult = async (id) => {
        const interval = setInterval(async () => {
            const res = await fetch(`http://localhost:8000/api/task-status/${id}/`)
            const data = await res.json()
            setStatus(data.status)

            if (data.status === 'SUCCESS') {
                setResult(data.result)
                clearInterval(pollingRef.current)
                pollingRef.current = null
            }

            if (data.status === 'FAILURE') {
                setResult('Something went wrong')
                clearInterval(pollingRef.current)
                pollingRef.current = null
            }
        }, 10000)
    }

    return (
        <div>
            <button onClick={handleClick}>Sag hallo</button>
            <p>Status: {status}</p>
            <p>Result: {result}</p>
        </div>
    )
}

export default HalloButton