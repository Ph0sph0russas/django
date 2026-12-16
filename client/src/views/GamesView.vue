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
    place: '',
    start_date: '',
    end_date: '',
    stage: '',
    status: ''
});

const tournaments = ref([])
const games = ref([])

const page = ref(0)
const pageItemsCount = ref(5)
const pagesCount = computed(() => {
    return Math.ceil(games.value.length / pageItemsCount.value)
})
const gamesFiltered = computed(() => {
    return games.value.slice(page.value * pageItemsCount.value,
        (page.value + 1) * pageItemsCount.value
    );
})

const gameToAdd = ref({})
const gameToEdit = ref({})


async function fetchStats() {
    const r = await axios.get("/api/games/stats");
    stats.value = r.data
}

async function fetchGames() {
    const r = await axios.get("/api/games/", {
        params: { ...filters.value }
    })
    games.value = r.data
}

async function fetchTournaments() {
    const r = await axios.get("/api/tournaments/");
    tournaments.value = r.data
}


async function onGameAdd() {
    await axios.post("/api/games/", {
        ...gameToAdd.value,
    });
    await fetchGames()
    await fetchStats()
}

async function onRemoveClick(game) {
    await axios.delete(`/api/games/${game.id}/`)
    await fetchGames()
    await fetchStats()
}

async function onGameEditClick(game) {
    gameToEdit.value = { ...game }
}


async function onGameUpdate() {
    await axios.put(`/api/games/${gameToEdit.value.id}/`, {
        ...gameToEdit.value,
    });
    await fetchGames()
    await fetchStats()
}

let timer = null;
watch(filters, () => {
    page.value = 0;
    clearTimeout(timer);
    timer = setTimeout(fetchGames, 300);
}, { deep: true });

onBeforeMount(async () => {
    fetchTournaments();
    fetchGames();
    fetchStats()
})

</script>

<template>

    <div>Всего игр: {{ stats?.count }}</div>
    <div>Завершённых: {{ stats?.ended }}</div>
    <div>Не начавшихся: {{ stats?.notStarted }}</div>
    <div>Начавшихся: {{ stats?.started }}</div>
    <div>Прерванных: {{ stats?.canceled }}</div>
    <div>Уникальных мест проведения: {{ stats?.uniquePlaces }}</div>


    <div class="p-2">
        <form @submit.prevent.stop="onGameAdd" v-if="isAuth && userRole==1">
            <div class="row">
                <!--SELECT-->
                <div class="col-auto">
                    <div class="form-floating">
                        <select name="" id="" class="form-select" v-model="gameToAdd.tournament" required>
                            <option :value="t.id" v-for="t in tournaments">{{ t.name }}</option>
                        </select>
                        <label for="floatingInput">Турнир</label>
                    </div>
                </div>

                <div class="col-auto">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="gameToAdd.place" required>
                        <label for="floatingInput">Место проведения</label>
                    </div>
                </div>

                <div class="col-auto">
                    <div class="form-floating">
                        <input type="date" class="form-control" v-model="gameToAdd.start_date" required>
                        <label for="floatingInput">Дата начала</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="date" class="form-control" v-model="gameToAdd.end_date" required>
                        <label for="floatingInput">Дата окончания</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="number" min="1" class="form-control" v-model="gameToAdd.stage" required>
                        <label for="floatingInput">Стадия</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="gameToAdd.status" required>
                        <label for="floatingInput">Статус</label>
                    </div>
                </div>

            </div>
            <div class="col-auto" style="margin-top: 10px;">
                <button class="btn btn-primary">Добавить</button>
            </div>
        </form>

        <br>
        Фильтры:
        <div class="row">
            <!--SELECT-->
            <div class="col-auto">
                <div class="form-floating">
                    <select name="" id="" class="form-select" v-model="filters.tournament">
                        <option value="">Все турниры</option>
                        <option :value="t.id" v-for="t in tournaments">{{ t.name }}</option>
                    </select>
                    <label for="floatingInput">Турнир</label>
                </div>
            </div>

            <div class="col-auto">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="filters.place">
                    <label for="floatingInput">Место проведения</label>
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
                    <input type="number" min="1" class="form-control" v-model="filters.stage">
                    <label for="floatingInput">Стадия</label>
                </div>
            </div>
            <div class="col-auto">
                <div class="form-floating">
                    <input type="text" class="form-control" v-model="filters.status">
                    <label for="floatingInput">Статус</label>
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
                    <th scope="col">Место проведения</th>
                    <th scope="col">Дата начала</th>
                    <th scope="col">Дата окончания</th>
                    <th scope="col">Стадия</th>
                    <th scope="col">Статус</th>
                    <th scope="col" v-if="isAuth && userRole==1">Действия</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="item in gamesFiltered" :key="item.id">
                    <th scope="row">{{ item.id }}</th>
                    <td>{{ item.tournament_instance?.name }}</td>
                    <td>{{ item.place }}</td>
                    <td>{{ item.start_date }}</td>
                    <td>{{ item.end_date }}</td>
                    <td>{{ item.stage }}</td>
                    <td>{{ item.status }}</td>
                    <td v-if="isAuth && userRole==1">
                        <button class="btn btn-success btn-sm me-1" @click="onGameEditClick(item)"
                            data-bs-toggle="modal" data-bs-target="#editGameModal">
                            <i class="bi bi-pencil"></i>
                        </button>
                        <button class="btn btn-danger btn-sm" @click="onRemoveClick(item)">
                            <i class="bi bi-x"></i>
                        </button>
                    </td>
                </tr>
                <tr v-if="gamesFiltered.length == 0">
                    <td colspan="8" class="text-center text-muted">Ничего не найдено</td>
                </tr>
            </tbody>
        </table>
    </div>



    <!-- Modal -->
    <div class="modal fade" id="editGameModal" tabindex="-1">
        <div class="modal-dialog" role="document">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title" id="exampleModalLongTitle">Редактировать</h5>
                </div>
                <div class="modal-body">
                    <div class="row">
                        <div class="col-auto">
                            <div class="form-floating">
                                <select name="" id="" class="form-select" v-model="gameToEdit.tournament" required>
                                    <option :value="t.id" v-for="t in tournaments">{{ t.name }}</option>
                                </select>
                                <label for="floatingInput">Турнир</label>
                            </div>
                        </div>

                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="text" class="form-control" v-model="gameToEdit.place" required>
                                <label for="floatingInput">Место проведения</label>
                            </div>
                        </div>

                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="date" class="form-control" v-model="gameToEdit.start_date" required>
                                <label for="floatingInput">Дата начала</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="date" class="form-control" v-model="gameToEdit.end_date" required>
                                <label for="floatingInput">Дата окончания</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="number" min="1" class="form-control" v-model="gameToEdit.stage" required>
                                <label for="floatingInput">Стадия</label>
                            </div>
                        </div>
                        <div class="col-auto">
                            <div class="form-floating">
                                <input type="text" class="form-control" v-model="gameToEdit.status" required>
                                <label for="floatingInput">Статус</label>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
                    <button type="button" data-bs-dismiss="modal" class="btn btn-primary"
                        @click="onGameUpdate">Сохранить</button>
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
                    2}}</a></li>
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
.game-item {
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