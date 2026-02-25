import { useRef, useState } from "react"
import { useNavigate, NavLink } from "react-router-dom"
import { axiosInstance } from "../../api/apiConfig"

export default function Register() {
    const navigate = useNavigate()
    const [loading, setLoading] = useState(false)
    const first_name = useRef()
    const last_name = useRef()
    const email = useRef()
    const password = useRef()
    const password2 = useRef(undefined)


    async function onSubmitForm(event) {
        event.preventDefault()
        const data = {
            first_name: first_name.current.value,
            last_name: last_name.current.value,
            email: email.current.value,
            password: password.current.value,
            password2: password2.current.value
          };

        setLoading(true)

        try {
            const response = await axiosInstance.post("registrieren", JSON.stringify(data))

            setLoading(false)

            navigate("/login")
        } catch (error) {
            setLoading(false)
            // TODO: handle errors
        }
    }

    return (
        <div className="register">
            <h2 className="title">Konto erstellen</h2>
            <form className="form" onSubmit={onSubmitForm}>
                <p className="form-txt">Vorname</p>                
                <input className="form-item input" type="text" autoComplete="off" id="first_name" ref={first_name} />
                <p className="form-txt">Nachname</p>
                <input className="form-item input" type="text" autoComplete="off" id="last_name" ref={last_name} />
                <p className="form-txt">Email</p>
                <input className="form-item input" type="email" autoComplete="off" id="email" ref={email} />
                <p className="form-txt">Passwort</p>
                <input className="form-item input" type="password" autoComplete="off" id="password" ref={password} />
                <p className="form-txt">Passwort wiederholen</p>
                <input className="form-item input" type="password" autoComplete="off" id="passwordConfirmation" ref={password2} />                    
                <button className="form-item button"disabled={loading} type="submit">Registrieren</button>
                <div className="form-signin">
                    <p className="form-txt signin">Bereits einen Account?</p>
                    <NavLink className={"nav-link signin"} to={"/login"}>Sign in</NavLink>
                </div>
            </form>
        </div>
    )
}