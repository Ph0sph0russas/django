import {defineStore} from "pinia";
import axios from 'axios';
import { onBeforeMount, ref } from 'vue';
import Cookies from 'js-cookie';


const useProfileStore=defineStore('profileStore', () =>{
    
    const isAuth = ref(false)
    const userName = ref(null)
    const userRole = ref(null)
    const userId=ref(null)

    async function fetchMe()
    {
        const r = await axios.get("/api/profile/me/")
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
        isAuth.value=r.data.is_authenticated;
        userName.value=r.data.is_authenticated ? r.data.username : null
        userRole.value=r.data.is_authenticated ? r.data.role : null
        userId.value = r.data.is_authenticated ? r.data.id : null
    }

    async function login(username, password){
        const r = await axios.post("/api/profile/login/", {
            username: username,
            password: password,
        })
        fetchMe()
    }

    async function logout()
    {
        await axios.post("/api/profile/logout/")
        fetchMe();
    }

    onBeforeMount(() =>{
    fetchMe()
    })

    return {
        isAuth,
        userName,
        userRole,
        userId,
        fetchMe,
        login,
        logout
    }
})

export default useProfileStore