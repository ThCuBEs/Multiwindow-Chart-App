import useAuth from "./useAuth"
import useAxiosPrivate from "./usePrivate"

export default function useUser() {

    const { isLoggedIn, setUser } = useAuth()
    const axiosPrivateInstance = useAxiosPrivate()

    async function getUser() {
        if (!isLoggedIn) {
            return
        }

        try {
            const { data } = await axiosPrivateInstance.get("/user")

            setUser(data)
        } catch (error) {
            console.log(error.response)
        }
    }

    return getUser
}