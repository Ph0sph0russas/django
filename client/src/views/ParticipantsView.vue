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



const stats = ref()
const filters = ref({
    tournament: '',
    stage: '',
    name: '',
    username: '',
    team_name: '',
    win_or_lose: ''
});

const applications = ref([])
const games = ref([])
const tournaments=ref([])
const participants = ref([])

const page = ref(0)
const pageItemsCount = ref(5)
const pagesCount = computed(() => {
    return Math.ceil(participants.value.length / pageItemsCount.value)
})
const participantsFiltered = computed(() => {
    return participants.value.slice(page.value * pageItemsCount.value,
        (page.value + 1) * pageItemsCount.value
    );
})


const participantToAdd = ref({})
const participantToEdit = ref({})

async function fetchStats() {
    const r = await axios.get("/api/participants/stats");
    stats.value = r.data
}

async function fetchParticipant() {
    const r = await axios.get("/api/participants/", {
        params: {...filters.value}
    });
    participants.value = r.data
}

async function fetchTournaments(){
    const r = await axios.get("/api/tournaments/")
    tournaments.value = r.data
}

async function fetchGames() {
    const r = await axios.get("/api/games/")
    games.value = r.data
}

async function fetchApplications() {
    const r = await axios.get("/api/applications/")
    console.log(r.data)
    applications.value = r.data
}



async function onParticipantAdd() {
    if (participantToAdd.value.win_or_lose == null) {
        participantToAdd.value.win_or_lose = false
    }
    await axios.post("/api/participants/", {
        ...participantToAdd.value,
    });
    await fetchParticipant()
    await fetchStats()
}

async function onRemoveClick(participant) {
    await axios.delete(`/api/participants/${participant.id}/`)
    await fetchParticipant()
    await fetchStats()
}

async function onParticipantEditClick(participant) {
    participantToEdit.value = { ...participant }
}


async function onParticipantUpdate() {
    await axios.put(`/api/participants/${participantToEdit.value.id}/`, {
        ...participantToEdit.value,
    });
    await fetchParticipant()
    await fetchStats()
}

let timer = null;
watch(filters, () => {
    page.value = 0;
    clearTimeout(timer);
    timer = setTimeout(fetchParticipant, 300);
}, { deep: true });


onBeforeMount(async () => {
    fetchApplications();
    fetchGames();
    fetchTournaments();
    fetchParticipant();
    fetchStats()
})

</script>

<template>

    <div v-if="isAuth">Всего участников: {{ stats?.count }} <br>
    Участников, выигравших свои игры: {{ stats?.winned }} <br>
    Участников, проигравших свои игры: {{ stats?.losed }}</div>


    <div class="p-2">
        <form @submit.prevent.stop="onParticipantAdd" v-if="isAuth && userRole==1">
            <div class="row">
                <!--SELECT-->
                <div class="col-auto">
                    <div class="form-floating">
                        <select name="" id="" class="form-select" v-model="participantToAdd.game" required>
                            <option :value="t.id" v-for="t in games">{{ t.tournament_instance?.name }} Стадия:{{ t.stage
                                }}</option>
                        </select>
                        <label for="floatingInput">Игра</label>
                    </div>
                </div>

                <!--SELECT-->
                <div class="col-auto">
                    <div class="form-floating">
                        <select name="" id="" class="form-select" v-model="participantToAdd.application" required>
                            <option :value="t.id" v-for="t in applications">{{ t.user_instance?.username }}, {{
                                t.team_name }}, {{ t.tournament_instance?.name }}</option>
                        </select>
                        <label for="floatingInput">Заявка</label>
                    </div>
                </div>

                <div class="col-auto">
                    <div class="form-check">
                        <input type="checkbox" class="form-check-input" v-model="participantToAdd.win_or_lose">
                        <label class="form-check-label" for="exampleCheck1">Победа/поражение</label>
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
                    <select class="form-select" v-model="filters.tournament">
                        <option value="">Все турниры</option>
                        <option :value="t.id" v-for="t in tournaments" :key="t.id">{{ t.name }}</option>
                    </select>
                    <label>Турнир</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="number" class="form-control" v-model="filters.stage">
                    <label>Стадия</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="filters.name">
                    <label>Никнейм</label>
                </div>
            </div>
            <div class="col-auto" v-if="isAuth && userRole==1">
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
                    <select class="form-select" v-model="filters.win_or_lose">
                        <option value="">Все</option>
                        <option value="true">Win</option>
                        <option value="false">Lose</option>
                    </select>
                    <label>Результат</label>
                </div>
            </div>
        </div>
    </div>
    <div>
        <table class="table align-middle">
            <thead>
                <tr>
                    <th scope="col">#</th>
                    <th scope="col">Турнир</th>
                    <th scope="col">Стадия</th>
                    <th scope="col">Никнейм</th>
                    <th scope="col">Пользователь</th>
                    <th scope="col">Команда</th>
                    <th scope="col">Результат</th>
                    <th scope="col" v-if="userRole == 1">Действия</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="item in participantsFiltered" :key="item.id">
                    <th scope="row">{{ item.id }}</th>
                    <td>{{ item.game_instance?.tournament_instance?.name }}</td>
                    <td>{{ item.game_instance?.stage }}</td>
                    <td>{{ item.application_instance?.name }}</td>
                    <td>{{ item.application_instance?.user_instance?.username }}</td>
                    <td>{{ item.application_instance?.team_name }}</td>
                    <td>
                        <span :class="item.win_or_lose ? 'text-success fw-bold' : 'text-danger fw-bold'">
                            {{ item.win_or_lose ? "Win" : "Lose" }}
                        </span>
                    </td>
                    <td v-if="userRole == 1">
                        <button class="btn btn-success btn-sm me-1" @click="onParticipantEditClick(item)"
                            data-bs-toggle="modal" data-bs-target="#editParticipantModal">
                            <i class="bi bi-pencil"></i>
                        </button>
                        <button class="btn btn-danger btn-sm" @click="onRemoveClick(item)">
                            <i class="bi bi-x"></i>
                        </button>
                    </td>
                </tr>
                <tr v-if="participantsFiltered.length == 0">
                    <td colspan="8" class="text-center text-muted">Ничего не найдено</td>
                </tr>
            </tbody>
        </table>
    </div>



    <!-- Modal -->
    <div class="modal fade" id="editParticipantModal" tabindex="-1">
        <div class="modal-dialog" role="document">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="exampleModalLongTitle">Редактировать</h5>
                </div>
                <div class="modal-body">
                    <div class="row">
                        <!--SELECT-->
                        <div class="col-auto">
                            <div class="form-floating">
                                <select name="" id="" class="form-select" v-model="participantToEdit.game" required>
                                    <option :value="t.id" v-for="t in games">{{ t.tournament_instance?.name }} Стадия:{{
                                        t.stage }}</option>
                                </select>
                                <label for="floatingInput">Игра</label>
                            </div>
                        </div>

                        <!--SELECT-->
                        <div class="col-auto">
                            <div class="form-floating">
                                <select name="" id="" class="form-select" v-model="participantToEdit.application"
                                    required>
                                    <option :value="t.id" v-for="t in applications">{{ t.user_instance?.username }}, {{
                                        t.team_name }}, {{ t.tournament_instance?.name }}</option>
                                </select>
                                <label for="floatingInput">Заявка</label>
                            </div>
                        </div>

                        <div class="col-auto">
                            <div class="form-check">
                                <input type="checkbox" class="form-check-input" v-model="participantToEdit.win_or_lose">
                                <label class="form-check-label" for="exampleCheck1">Победа/поражение</label>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button type="button" data-bs-dismiss="modal" class="btn btn-primary"
                        @click="onParticipantUpdate">Сохранить</button>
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
.participant-item {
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