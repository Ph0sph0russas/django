<script setup>
import { ref, onBeforeMount, computed, watch } from 'vue';
import axios from 'axios';
import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore()
const {
    userRole,
    userId,
    isAuth
} = storeToRefs(profileStore)

const stats = ref()
const filters = ref({
    id: '',
    name: '',
    username: '',
    team_name: '',
    tournament: '',
    approval: ''
});

const users = ref([])
const tournaments = ref([])
const applications = ref([])

const pagesCount = computed(() => {
    return Math.ceil(applications.value.length / pageItemsCount.value);
});
const page = ref(0)
const pageItemsCount = ref(5)

const applicationsFiltered = computed(() => {
    return applications.value.slice(page.value * pageItemsCount.value,
        (page.value + 1) * pageItemsCount.value
    );
})
const applicationToAdd = ref({})

const applicationToEdit = ref({})
const applicationEditImageUrl = ref()
const applicationEditPictureRef = ref()

const applicationImageUrlCheck = ref()

const applicationAddPictureRef = ref()
const applicationAddImageUrl = ref()


async function fetchStats() {
    const r = await axios.get("/api/applications/stats");
    stats.value = r.data
}

async function fetchApplications() {
    const r = await axios.get("/api/applications/", {
        params: { ...filters.value }
    })
    applications.value = r.data
}

async function fetchTournaments() {
    const r = await axios.get("/api/tournaments/");
    tournaments.value = r.data
}

async function fetchUsers() {
    const r = await axios.get("/api/users/")
    console.log(r.data)
    users.value = r.data
}

async function onApplicationAdd() {
    const formData = new FormData()
    formData.append('picture', applicationAddPictureRef.value.files[0])


    formData.set('name', applicationToAdd.value.name)
    formData.set('tournament', applicationToAdd.value.tournament)
    formData.set('approval', applicationToAdd.value.approval ? 'true' : 'false')
    formData.set('team_name', applicationToAdd.value.team_name)
    if (userRole.value == 2) {
        formData.set('user', userId.value)
    }
    else if (userRole.value == 1) {
        formData.set('user', applicationToAdd.value.user)
    }



    await axios.post("/api/applications/", formData, {
        headers: {
            'Content-Type': 'multipart/form-data'
        }
    })
    await fetchApplications()
    await fetchStats()
}


async function onRemoveClick(application) {
    await axios.delete(`/api/applications/${application.id}/`)
    await fetchApplications()
    await fetchStats()
}

async function applicationsAddPictureChange() {
    applicationAddImageUrl.value = URL.createObjectURL(applicationAddPictureRef.value.files[0])
}

async function applicationsEditPictureChange() {
    applicationEditImageUrl.value = URL.createObjectURL(applicationEditPictureRef.value.files[0])
}

async function checkApplicationPictureClick(picture) {
    applicationImageUrlCheck.value = picture ? picture : null;
}


async function onApplicationEditClick(application) {
    applicationToEdit.value = { ...application }
    applicationEditImageUrl.value = application.preview ? application.preview : null;
}

async function onApplicationUpdate() {
    const formData = new FormData()
    if (applicationEditPictureRef.value && applicationEditPictureRef.value.files[0]) {
        formData.append('picture', applicationEditPictureRef.value.files[0])
    }

    formData.set('name', applicationToEdit.value.name)
    formData.set('tournament', applicationToEdit.value.tournament)
    formData.set('approval', applicationToEdit.value.approval)
    formData.set('team_name', applicationToEdit.value.team_name)
    if (userRole.value == 2) {
        formData.set('user', userId.value)
    }
    else if (userRole.value == 1) {
        formData.set('user', applicationToEdit.value.user)
    }


    await axios.patch(`/api/applications/${applicationToEdit.value.id}/`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data'
        }
    })
    await fetchApplications()
    await fetchStats()
}


let timer = null;
watch(filters, () => {
    page.value = 0;
    clearTimeout(timer);
    timer = setTimeout(fetchApplications, 300);
}, { deep: true });


onBeforeMount(async () => {
    fetchUsers();
    fetchTournaments();
    fetchApplications();
    fetchStats();
})

</script>

<template>
    <div v-if="isAuth && userRole==1">Всего заявок: {{ stats?.count }} <br>
    Одобренных заявок: {{ stats?.approved }} <br>
    Неодобренных заявок: {{ stats?.notApproved }}</div>
    <div class="p-2" v-if="isAuth">
        <form @submit.prevent.stop="onApplicationAdd">
            <div class="row">
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="applicationToAdd.name" required>
                        <label for="floatingInput">Имя</label>
                    </div>
                </div>

                <div class="col-auto">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="applicationToAdd.team_name" required>
                        <label for="floatingInput">Название команды</label>
                    </div>
                </div>

                <!--SELECT-->
                <div class="col-auto">
                    <div class="form-floating">
                        <select name="" id="" class="form-select" v-model="applicationToAdd.tournament" required>
                            <option :value="t.id" v-for="t in tournaments">{{ t.name }}</option>
                        </select>
                        <label for="floatingInput">Турнир</label>
                    </div>
                </div>

                <div v-if="userRole == 1" class="col-auto">
                    <div class="form-check">
                        <input type="checkbox" class="form-check-input" v-model="applicationToAdd.approval">
                        <label class="form-check-label" for="exampleCheck1">Одобрение</label>
                    </div>
                </div>
                <!--SELECT-->
                <div class="col-auto">

                    <div v-if="userRole == 1" class="form-floating">
                        <select name="" id="" class="form-select" v-model="applicationToAdd.user" required>
                            <option :value="t.id" v-for="t in users">{{ t.username }}</option>
                        </select>
                        <label for="floatingInput">Пользователь</label>
                    </div>
                </div>
                <div class="col-auto">
                    <input class="form-control" type="file" ref="applicationAddPictureRef" required
                        @change="applicationsAddPictureChange">
                </div>
                <div class="col-auto">
                    <img :src="applicationAddImageUrl" style="max-height: 60px;" alt="">
                </div>

            </div>
            <div class="col-auto" style="margin-top: 10px;">
                <button class="btn btn-primary">Добавить</button>
            </div>
        </form>
        Фильтры:
        <br>
        <div class="row">
            <div class="col-auto">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="filters.name">
                    <label>Имя на турнире</label>
                </div>
            </div>
            <div class="col-auto" v-if="userRole == 1">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="filters.username">
                    <label>Пользователь</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="filters.team_name">
                    <label>Команда</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <select class="form-select" v-model="filters.tournament">
                        <option value="">Все турниры</option>
                        <option :value="t.id" v-for="t in tournaments" :key="t.id">{{ t.name }}</option>
                    </select>
                    <label>Турнир</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <select class="form-select" v-model="filters.approval">
                        <option value="">Все</option>
                        <option value="true">Approved</option>
                        <option value="false">Not approved</option>
                    </select>
                    <label>Одобрение</label>
                </div>
            </div>
        </div>
    </div>
    <div>
        <table class="table align-middle">
            <thead>
                <tr>
                    <th scope="col">#</th>
                    <th scope="col">Имя на турнире</th>
                    <th scope="col">Пользователь</th>
                    <th scope="col">Команда</th>
                    <th scope="col">Турнир</th>
                    <th scope="col">Одобрение</th>
                    <th scope="col">Изображение</th>
                    <th scope="col">Действия</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="item in applicationsFiltered" :key="item.id">
                    <th scope="row">{{ item.id }}</th>
                    <td>{{ item.name }}</td>
                    <td>{{ item.user_instance?.username }}</td>
                    <td>
                        {{ item.team_name }}
                        <span v-if="item.place" class="text-muted">({{ item.place }})</span>
                    </td>
                    <td>{{ item.tournament_instance?.name }}</td>
                    <td>
                        <span :class="item.approval ? 'text-success fw-bold' : 'text-danger fw-bold'">
                            {{ item.approval ? "Approved" : "Not approved" }}
                        </span>
                    </td>
                    <td>
                        <img v-if="item.picture" :src="item.picture" style="max-height: 50px; cursor: pointer;"
                            @click="checkApplicationPictureClick(item.picture)" data-bs-toggle="modal"
                            data-bs-target="#checkApplicationPicture" alt="">
                        <span v-else>—</span>
                    </td>
                    <td>
                        <button class="btn btn-success btn-sm me-1" @click="onApplicationEditClick(item)"
                            data-bs-toggle="modal" data-bs-target="#editApplicationModal">
                            <i class="bi bi-pencil"></i>
                        </button>
                        <button class="btn btn-danger btn-sm" @click="onRemoveClick(item)">
                            <i class="bi bi-x"></i>
                        </button>
                    </td>
                </tr>
                <tr v-if="applicationsFiltered.length == 0">
                    <td colspan="8" class="text-center text-muted">Ничего не найдено</td>
                </tr>
            </tbody>
        </table>
    </div>



    <!-- Modal for picture -->
    <div class="modal fade" id="checkApplicationPicture" tabindex="-1">
        <div class="modal-dialog" role="document">
            <div class="modal-content">
                <div class="modal-body">
                    <div class="row">
                        <img :src="applicationImageUrlCheck" style="max-height: 400px;" alt="">
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                </div>
            </div>
        </div>
    </div>

    <!-- Modal -->
    <div class="modal fade" id="editApplicationModal" tabindex="-1">
        <div class="modal-dialog" role="document">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="exampleModalLongTitle">Редактировать</h5>
                </div>
                <div class="modal-body">
                    <div class="row">
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="text" class="form-control" v-model="applicationToEdit.name" required>
                                <label for="floatingInput">Имя</label>
                            </div>
                        </div>

                        <div class="col-auto" v-if="userRole == 1">
                            <div class="form-floating">
                                <input type="text" class="form-control" v-model="applicationToEdit.team_name" required>
                                <label for="floatingInput">Название команды</label>
                            </div>
                        </div>

                        <!--SELECT-->
                        <div class="col-auto" v-if="userRole == 1">
                            <div class="form-floating">
                                <select name="" id="" class="form-select" v-model="applicationToEdit.tournament"
                                    required>
                                    <option :value="t.id" v-for="t in tournaments">{{ t.name }}</option>
                                </select>
                                <label for="floatingInput">Турнир</label>
                            </div>
                        </div>

                        <div v-if="userRole == 1" class="col-auto">
                            <div class="form-check">
                                <input type="checkbox" class="form-check-input" v-model="applicationToEdit.approval">
                                <label class="form-check-label" for="exampleCheck1">Одобрение</label>
                            </div>
                        </div>
                        <!--SELECT-->
                        <div v-if="userRole == 1" class="col-auto">
                            <div class="form-floating">
                                <select name="" id="" class="form-select" v-model="applicationToEdit.user" required>
                                    <option :value="t.id" v-for="t in users">{{ t.username }}</option>
                                </select>
                                <label for="floatingInput">Пользователь</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <input class="form-control" type="file" ref="applicationEditPictureRef" required
                                @change="applicationsEditPictureChange">
                        </div>
                        <div class="col-auto">
                            <img :src="applicationEditImageUrl" style="max-height: 60px;" alt="">
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button type="button" data-bs-dismiss="modal" class="btn btn-primary"
                        @click="onApplicationUpdate">Сохранить</button>
                </div>
            </div>

        </div>
    </div>

    <nav aria-label="Page navigation example">
        <ul class="pagination justify-content-center">
            <li class="page-item" :class="{ disabled: page <= 0 }">
                <a class="page-link" href="#" tabindex="-1" aria-disabled="true" @click="page -= 1">Previous</a>
            </li>
            <li @click="page = page - 1" class="page-item" v-if="page - 1 >= 0"><a class="page-link" href="#">{{ page
            }}</a>
            </li>
            <li class="page-item active"><span class="page-link">{{ page + 1 }}</span></li>
            <li @click="page = page + 1" class="page-item" v-if="page + 1 < pagesCount"><a class="page-link" href="#">{{
                page +
                2 }}</a></li>
            <li @click="page = page + 2" class="page-item" v-if="page + 2 < pagesCount"><a class="page-link" href="#">{{
                page +
                3 }}</a></li>
            <li @click="page = page + 3" class="page-item" v-if="page + 3 < pagesCount"><a class="page-link" href="#">{{
                page +
                4 }}</a></li>
            <li class="page-item" :class="{ disabled: page >= pagesCount - 1 }">
                <a class="page-link" href="#" @click="page += 1">Next</a>
            </li>
        </ul>
    </nav>


</template>
<style scoped>
.application-item {
    padding: 0.5rem;
    margin: 0.5rem 0;
    border: 1px solid silver;
    border-radius: 8px;
    display: grid;
    grid-template-columns: 1fr auto auto auto;
    align-items: center;
    gap: 16px;
}
</style>