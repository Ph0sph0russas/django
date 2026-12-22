<script setup>
import { ref, onBeforeMount, computed, watch } from 'vue';
import axios from 'axios';
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore()
const {
    userRole,
    isAuth,
} = storeToRefs(profileStore)



const page = ref(0)
const pageItemsCount = ref(5)
const tournamentsFiltered = computed(() => {
    return tournaments.value.slice(page.value * pageItemsCount.value,
        (page.value + 1) * pageItemsCount.value
    );
})
const pagesCount = computed(() => {
    return Math.ceil(tournaments.value.length / pageItemsCount.value)
})

const stats = ref()
const filters = ref({
    name: '', prize: '', rules: '',
    stages_count: '', g_power_limit: '',
    start_date: '', end_date: ''
});

const tournaments = ref([])

const tournamentToEdit = ref({})
const tournamentEditImageUrl = ref()
const tournamentEditImageUrlArray = ref([])
const tournamentEditPictureRef = ref()
const tournamentEditPicturesArrayRef = ref([])


const tournamentImageUrlCheck = ref()
const tournamentImagesUrlsCheck = ref([])


const tournamentToAdd = ref({})
const tournamentAddPictureRef = ref()
const tournamentAddPicturesArrayRef = ref([])

const tournamentAddImageUrlArray = ref([])
const tournamentAddImageUrl = ref()


async function fetchStats() {
    const r = await axios.get("/api/tournaments/stats");
    stats.value = r.data
}

async function fetchTournaments() {
    const r = await axios.get("/api/tournaments/", {
        params:{...filters.value}
    });
    tournaments.value = r.data
}

async function checkTournamentPictureClick(picture, tournament) {
    tournamentImageUrlCheck.value = picture ? picture : null;
    tournamentImagesUrlsCheck.value = []
    try {
        const r = await axios.get(`/api/tournament_pictures/`, {
            params: {
                tournament: tournament.id
            }
        })
        tournamentImagesUrlsCheck.value = r.data
    } catch (error) {
        console.log(error.response)
    }

}


async function tournamentsAddPictureChange() {
    tournamentAddImageUrl.value = URL.createObjectURL(tournamentAddPictureRef.value.files[0])
    tournamentAddPicturesArrayRef.value.push(tournamentAddPictureRef.value.files[0])
    tournamentAddImageUrlArray.value.push(tournamentAddImageUrl.value)
}

async function tournamentsEditPictureChange() {
    tournamentEditImageUrl.value = URL.createObjectURL(tournamentEditPictureRef.value.files[0])
    tournamentEditPicturesArrayRef.value.push(tournamentEditPictureRef.value.files[0])
    tournamentEditImageUrlArray.value.push(tournamentEditImageUrl.value)
}


async function onTournamentAdd() {
    const formData = new FormData();
    formData.append('preview', tournamentAddPictureRef.value.files[0])
    formData.set('name', tournamentToAdd.value.name)
    formData.set('start_date', tournamentToAdd.value.start_date)
    formData.set('end_date', tournamentToAdd.value.end_date)
    formData.set('stages_count', tournamentToAdd.value.stages_count)
    formData.set('prize', tournamentToAdd.value.prize)
    formData.set('g_power_limit', tournamentToAdd.value.g_power_limit)
    formData.set('rules', tournamentToAdd.value.rules)


    const newTournament = await axios.post("/api/tournaments/", formData, {
        headers: {
            'Content-Type': 'multipart/form-data'
        }
    });

    for (const fileImage of tournamentAddPicturesArrayRef.value) {
        const formDataImage = new FormData()
        formDataImage.append('tournament', newTournament.data.id)
        formDataImage.append('picture', fileImage)
        await axios.post("/api/tournament_pictures/", formDataImage, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        })
    }
    tournamentAddImageUrl.value = null;
    tournamentAddPicturesArrayRef.value = []
    tournamentAddPictureRef.value.value = null;
    tournamentAddImageUrlArray.value = []
    await fetchTournaments()
    await fetchStats()
}

async function onRemoveClick(tournament) {
    await axios.delete(`/api/tournaments/${tournament.id}/`)
    await fetchTournaments()
    await fetchStats()
}

async function onTournamentEditClick(tournament) {
    tournamentToEdit.value = { ...tournament }

    tournamentEditImageUrl.value = tournament.preview ? tournament.preview : null
}

function onTournamentEditDismiss() {
    tournamentEditImageUrl.value = null;
    tournamentEditImageUrlArray.value = []
    tournamentEditPicturesArrayRef.value = []
    tournamentEditPictureRef.value.value = null

}

async function onTournamentUpdate() {


    const formData = new FormData();
    if (tournamentEditPictureRef.value && tournamentEditPictureRef.value.files[0]) {
        formData.append('preview', tournamentEditPictureRef.value.files[0]);
    }

    formData.set('name', tournamentToEdit.value.name)
    formData.set('start_date', tournamentToEdit.value.start_date)
    formData.set('end_date', tournamentToEdit.value.end_date)
    formData.set('stages_count', tournamentToEdit.value.stages_count)
    formData.set('prize', tournamentToEdit.value.prize)
    formData.set('g_power_limit', tournamentToEdit.value.g_power_limit)
    formData.set('rules', tournamentToEdit.value.rules)

    await axios.patch(`/api/tournaments/${tournamentToEdit.value.id}/`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data'
        }
    });

    if (tournamentEditPicturesArrayRef.value.length > 0) {
        const responseOldPic = await axios.get(`/api/tournament_pictures/`)

        const oldPics = responseOldPic.data.filter(pic => pic.tournament === tournamentToEdit.value.id)
        for (const fileImage of oldPics) {
            await axios.delete(`/api/tournament_pictures/${fileImage.id}/`)
        }
        for (const newImage of tournamentEditPicturesArrayRef.value) {
            const formDataImage = new FormData()
            formDataImage.append('tournament', tournamentToEdit.value.id)
            formDataImage.append('picture', newImage)
            await axios.post("/api/tournament_pictures/", formDataImage, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            })
        }
    }

    tournamentEditImageUrl.value = null;
    tournamentEditImageUrlArray.value = []
    tournamentEditPicturesArrayRef.value = []
    tournamentEditPictureRef.value.value = null

    await fetchTournaments()
}

let timer = null;

watch(filters, () => {
    page.value = 0;
    clearTimeout(timer);
    timer = setTimeout(fetchTournaments, 300);
}, { deep: true });


onBeforeMount(async () => {
    fetchStats();
    fetchTournaments();
})

</script>

<template>
    <a v-if="isAuth && userRole==1" href="/api/tournaments/generate-excel/">Скачать excel</a>
    <div v-if="isAuth">Всего турниров: {{ stats?.count }} <br>
    Минимальное зафиксированное ограничение g_силы: {{ stats?.min }} <br>
    Максимальное зафиксированное ограничение g_силы: {{ stats?.max }}
    </div>
    <div class="p-2">
        <form @submit.prevent.stop="onTournamentAdd" v-if="isAuth && userRole==1">
            <div class="row">
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="tournamentToAdd.name" required>
                        <label for="floatingInput">Название</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="date" class="form-control" v-model="tournamentToAdd.start_date" required>
                        <label for="floatingInput">Дата начала</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="date" class="form-control" v-model="tournamentToAdd.end_date" required>
                        <label for="floatingInput">Дата окончания</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="number" min="1" class="form-control" v-model="tournamentToAdd.stages_count"
                            required>
                        <label for="floatingInput">Количество стадий</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="tournamentToAdd.prize" required>
                        <label for="floatingInput">Приз</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="number" min="250" class="form-control" v-model="tournamentToAdd.g_power_limit"
                            required>
                        <label for="floatingInput">Ограничение силы</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="tournamentToAdd.rules" required>
                        <label for="floatingInput">Правила</label>
                    </div>
                </div>
                <div class="col-auto">
                    <input class="form-control" type="file" ref="tournamentAddPictureRef" required
                        @change="tournamentsAddPictureChange">
                </div>
                <div class="col-auto">
                    <div v-for="pic in tournamentAddImageUrlArray"><img :src="pic" style="max-height: 60px;" alt="">
                    </div>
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
                    <label for="floatingInput">Название</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="date" class="form-control" v-model="filters.start_date">
                    <label for="floatingInput">Дата начала</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="date" class="form-control" v-model="filters.end_date">
                    <label for="floatingInput">Дата окончания</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="number" min="1" class="form-control" v-model="filters.stages_count">
                    <label for="floatingInput">Количество стадий</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="filters.prize">
                    <label for="floatingInput">Приз</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="number" min="250" class="form-control" v-model="filters.g_power_limit">
                    <label for="floatingInput">Ограничение силы</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="filters.rules">
                    <label for="floatingInput">Правила</label>
                </div>
            </div>
        </div>
    </div>
    <div>
        <table class="table align-middle">
            <thead>
                <tr>
                    <th scope="col">#</th>
                    <th scope="col">Название</th>
                    <th scope="col">Дата начала</th>
                    <th scope="col">Дата окончания</th>
                    <th scope="col">Стадий</th>
                    <th scope="col">Приз</th>
                    <th scope="col">Ограничение силы</th>
                    <th scope="col">Правила</th>
                    <th scope="col">Превью</th>
                    <th scope="col" v-if="isAuth && userRole==1">Действия</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="item in tournamentsFiltered" :key="item.id">
                    <th scope="row">{{ item.id }}</th>
                    <td>{{ item.name }}</td>
                    <td>{{ item.start_date }}</td>
                    <td>{{ item.end_date }}</td>
                    <td>{{ item.stages_count }}</td>
                    <td>{{ item.prize }}</td>
                    <td>{{ item.g_power_limit }}</td>
                    <td>{{ item.rules }}</td>
                    <td>
                        <img v-if="item.preview" :src="item.preview" style="max-height: 50px; cursor: pointer;"
                            @click="checkTournamentPictureClick(item.preview, item)" data-bs-toggle="modal"
                            data-bs-target="#checkTournamentPicture" alt="">
                        <span v-else>—</span>
                    </td>
                    <td v-if="isAuth && userRole==1">
                        <button class="btn btn-success btn-sm me-1" @click="onTournamentEditClick(item)"
                            data-bs-toggle="modal" data-bs-target="#editTournamentModal">
                            <i class="bi bi-pencil"></i>
                        </button>
                        <button class="btn btn-danger btn-sm" @click="onRemoveClick(item)">
                            <i class="bi bi-x"></i>
                        </button>
                    </td>
                </tr>
            </tbody>
        </table>
    </div>


    <!-- Modal for picture -->
    <div class="modal fade" id="checkTournamentPicture" tabindex="-1">
        <div class="modal-dialog" role="document">
            <div class="modal-content">
                <div class="modal-body">
                    <div v-if="tournamentImagesUrlsCheck.length > 0" id="carouselExampleControls" class="carousel slide"
                        data-bs-ride="carousel">
                        <div class="carousel-inner">
                            <div v-for="item in tournamentImagesUrlsCheck" class="carousel-item"
                                :class="{ active: item.picture === tournamentImagesUrlsCheck[0].picture }">
                                <img :src="item.picture" class="d-block w-100"
                                    style="max-height:400px; height: 400px; object-fit: contain; background-color: #000;"
                                    alt="">
                            </div>
                        </div>
                        <button class="carousel-control-prev" type="button" data-bs-target="#carouselExampleControls"
                            data-bs-slide="prev">
                            <span class="carousel-control-prev-icon" aria-hidden="true"></span>
                            <span class="visually-hidden">Previous</span>
                        </button>
                        <button class="carousel-control-next" type="button" data-bs-target="#carouselExampleControls"
                            data-bs-slide="next">
                            <span class="carousel-control-next-icon" aria-hidden="true"></span>
                            <span class="visually-hidden">Next</span>
                        </button>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                </div>
            </div>
        </div>
    </div>



    <!-- Modal for Edit -->
    <div class="modal fade" id="editTournamentModal" tabindex="-1">
        <div class="modal-dialog" role="document">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="exampleModalLongTitle">Редактировать</h5>
                </div>
                <div class="modal-body">
                    <div class="row">
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="text" class="form-control" v-model="tournamentToEdit.name" required>
                                <label for="floatingInput">Название</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="date" class="form-control" v-model="tournamentToEdit.start_date" required>
                                <label for="floatingInput">Дата начала</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="date" class="form-control" v-model="tournamentToEdit.end_date" required>
                                <label for="floatingInput">Дата окончания</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="number" min="1" class="form-control"
                                    v-model="tournamentToEdit.stages_count" required>
                                <label for="floatingInput">Количество стадий</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="text" class="form-control" v-model="tournamentToEdit.prize" required>
                                <label for="floatingInput">Приз</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="number" min="250" class="form-control"
                                    v-model="tournamentToEdit.g_power_limit" required>
                                <label for="floatingInput">Ограничение силы</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="text" class="form-control" v-model="tournamentToEdit.rules" required>
                                <label for="floatingInput">Правила</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <input class="form-control" type="file" ref="tournamentEditPictureRef"
                                @change="tournamentsEditPictureChange">
                        </div>
                        <div class="col-auto">
                            <div v-for="pic in tournamentEditImageUrlArray"><img :src="pic" style="max-height: 60px;"
                                    alt=""></div>
                        </div>

                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal"
                        @click="onTournamentEditDismiss">Закрыть</button>
                    <button type="button" data-bs-dismiss="modal" class="btn btn-primary"
                        @click="onTournamentUpdate">Сохранить</button>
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
            <li @click="page = page + 1" class="page-item" v-if="page + 1 < pagesCount"><a class="page-link" href="#">
                    {{ page + 2 }}</a></li>
            <li @click="page = page + 2" class="page-item" v-if="page + 2 < pagesCount"><a class="page-link" href="#">
                    {{ page + 3 }}</a></li>
            <li @click="page = page + 3" class="page-item" v-if="page + 3 < pagesCount"><a class="page-link" href="#">
                    {{ page + 4 }}</a></li>
            <li class="page-item" :class="{ disabled: page >= pagesCount - 1 }">
                <a class="page-link" href="#" @click="page += 1">Next</a>
            </li>
        </ul>
    </nav>

</template>

<style scoped>
.tournament-item {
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