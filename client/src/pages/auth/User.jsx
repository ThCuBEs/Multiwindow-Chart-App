import React, { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import useAuth from "../../hooks/useAuth"
import useLogout from "../../hooks/useLogout"
import useUser from "../../hooks/useUser"

export default function User() {

    const { user } = useAuth()

    const navigate = useNavigate()
    const logout = useLogout()
    const [loading, setLoading] = useState(false)
    const getUser = useUser()

    useEffect(() => {
        getUser()
    }, [])


    async function onLogout() {
        setLoading(true)

        await logout()
        navigate("/")
    }
    
    return (
        <div>
            <h4>Id: {user?.id}</h4>
            <h4>username: {user?.username}</h4>
            <h4>email: {user?.email}</h4>
            <h4>Vorname: {user?.first_name}</h4>
            <h4>Nachname: {user?.last_name}</h4>
            <h4>Is staff: {user?.is_staff}</h4>
            <h4>Is admin: {user?.is_admin}</h4>
            <button disabled={loading} type="button" onClick={onLogout}>Logout</button>
        </div>
    )
}