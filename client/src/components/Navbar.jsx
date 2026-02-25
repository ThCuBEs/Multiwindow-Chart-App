import React, { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import useAuth from "../hooks/useAuth";
import useLogout from "../hooks/useLogout";

import burgermenusvg from "../static/svg/burger-menu.svg";

export default function Navbar() {
  const { isLoggedIn } = useAuth();

  const navigate = useNavigate()
  const logout = useLogout()
  const [loading, setLoading] = useState(false)
  
  const [isChecked, setIsChecked] = useState(false)
  
  async function onLogout() {
      setLoading(true)

      await logout()
      navigate("/")
      window.location.reload(true)
  }

  return (
    <nav className="navbar">
      <div className="container">
        <div className="menu-collapse">
          <input type="checkbox" checked={isChecked} onChange={() => setIsChecked(!isChecked)} id="menu"/>
          <label for="menu">
            <img src={ burgermenusvg } alt="burger-menu" id="burgermenu"/>
          </label>
          <div className="menu-content">
            <div className="menu-wrapper">
              <ul>
                <li className="menu-item"><NavLink className={"nav-link"} to={"/"} onClick={() => setIsChecked(false)}>Home</NavLink></li>
                <li className="menu-item"><NavLink className={"nav-link"} to={"/login"} onClick={() => setIsChecked(false)}>Login</NavLink></li>
                <li className="menu-item"><NavLink className={"nav-link"} to={"/registrieren"} onClick={() => setIsChecked(false)}>Registrieren</NavLink></li>
                <li className="menu-item"><NavLink className={"nav-link"} to={"/user"} onClick={() => setIsChecked(false)}>User</NavLink></li>
              </ul>
            </div>
          </div>
        </div>
        <div className="links">
          <li className="nav-item home"><NavLink className={"nav-link"} to={"/"}>Home</NavLink></li>
          <div className="loginstatus">
            {isLoggedIn ? (
                <>
                  <li className="nav-item user-link"><NavLink className={"nav-link"} to={"/user"}>User</NavLink></li>
                  <button className="nav-item logout-link" disabled={loading} type="button" onClick={onLogout}>Logout</button>
                </>
            ) : (
                <>
                    <li className="nav-item login-link"><NavLink className={"nav-link"} to={"/login"}>Login</NavLink></li>
                    <li className="nav-item register-link"><NavLink className={"nav-link"} to={"/registrieren"}>Registrieren</NavLink></li>
                </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
