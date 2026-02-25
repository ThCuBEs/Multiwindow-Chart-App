//React Main Imports
import { Routes, Route, Navigate } from "react-router-dom"
import { useEffect } from "react"

//Components
import PersistLogin from "./components/PersistLogin"

//Layout
import MainLayout from "./layouts/MainLayout"
import NoLayout from "./layouts/NoLayout"

//Middlewares
import AuthMiddleware from "./middlewares/AuthMiddleware"

//Pages
import Login from "./pages/auth/Login"
import Register from "./pages/auth/Register"
import Home from "./pages/Home"
import User from "./pages/auth/User"
import HalloButton from "./pages/api/api"

//Static
import "./static/css/main.css"

//Test
import Test from "./pages/test"
import Testdownload from "./pages/test_get_stocks_list"
import Websocket from "./pages/test_websocket"
import Websocket2 from "./pages/test_full_websockets"
import Windowmanager from "./pages/windowmanager/Windowmanager"
import Chart from "./pages/test_chart"




function App() {
  
  useEffect(() => {
    document.documentElement.lang = "de";
  }, []);

  return <>
    
    <Routes>
      
      <Route element={<MainLayout />}>
        <Route path="/" element={<PersistLogin />}>
          <Route index exact element={<Home />}></Route>
          <Route path="login" element={<Login />}></Route>
          <Route path="registrieren" element={<Register />}></Route>
          <Route path="user" element={<AuthMiddleware />}>
            <Route index element={<User />}></Route>
          </Route>
          <Route path="api/hallo" element={<HalloButton />}></Route>
        </Route>
      </Route>
      
      <Route element={<NoLayout />}>
        <Route path="test" element={<Test />}></Route>
        <Route path="chart" element={<Chart />}></Route>
        <Route path="test_download" element={<Testdownload />}></Route>
        <Route path="websocket" element={<Websocket />}></Route>
        <Route path="websocket2" element={<Websocket2 />}></Route>
        <Route path="windowmanager" element={<Windowmanager />}></Route>
        <Route path="*" element={<Navigate to="/" />}></Route>
      </Route>

    </Routes>
    
  </>
}

export default App;