import React, { useState } from "react"
import { useNavigate, useLocation, NavLink } from "react-router-dom"
import { axiosInstance } from "../../api/apiConfig"
import useAuth from "../../hooks/useAuth"

export default function Login() {

    const { setAccessToken, setCSRFToken, setIsLoggedIn } = useAuth()
    const navigate = useNavigate()
    const location = useLocation()
    const fromLocation = location?.state?.from?.pathname || "/"
    const [loading, setLoading] = useState(false)
    const [email, setEmail] = useState()
    const [password, setPassword] = useState()

    function onEmailChange(event) {
        setEmail(event.target.value)
    }

    function onPasswordChange(event) {
        setPassword(event.target.value)
    }

    async function onSubmitForm(event) {
        event.preventDefault()

        setLoading(true)

        try {
            const response = await axiosInstance.post("login", JSON.stringify({
                email,
                password
            }))

            setAccessToken(response?.data?.access_token)
            setCSRFToken(response.headers["x-csrftoken"])
            setIsLoggedIn(true);
            setEmail()
            setPassword()
            setLoading(false)

            navigate(fromLocation, { replace: true })
        } catch (error) {
            setLoading(false)
            // TODO: handle errors
        }
    }

    return (
        <div className="login">
            <h2 className="title">Anmelden</h2>
            <form className="form" onSubmit={onSubmitForm}>
                <p className="form-txt">Username oder E-mail Adresse</p>
                <input className="form-item input" type="email" autoComplete="off" id="email" onChange={onEmailChange} />
                <p className="form-txt">Passwort</p>
                <input className="form-item input" type="password" autoComplete="off" id="password" onChange={onPasswordChange} />
                <NavLink className={"nav-link"} to={"/"}>Passwort vergessen?</NavLink>
                <button className="form-item button" disabled={loading} type="submit">Login</button>
            </form>
            <div className="form-signup">
                    <p className="form-txt signup">Noch keinen Account? </p>
                    <NavLink className={"nav-link signup"} to={"/registrieren"}> Sign up ;)</NavLink>
            </div>
        </div>
    )
}