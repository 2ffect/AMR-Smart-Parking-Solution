<!-- src/components/SelectedCarBox.vue -->
<template>
  <div class="card" v-if="carView">
    <div class="card-head">
      <div class="title">선택된 차량 정보</div>
      <button class="ghost" @click="store.selectCar(null)">해제 ✕</button>
    </div>

    <div class="info">
      <div><strong>차량번호</strong><span>{{ carView.car_number }}</span></div>
      <div><strong>입차시간</strong><span>{{ carView.entry_date }} / {{ carView.entry_time }}</span></div>
      <div><strong>주차위치</strong><span>{{ carView.spot_code }}</span></div>
    </div>

    <div class="btns">
      <button class="btn btn--move" @click="showMoveTargets = !showMoveTargets">⚙️ 주차면 이동</button>
      <button class="btn btn--exit" @click="exitCar">🚗 출차 요청</button>
    </div>

    <div v-if="showMoveTargets" class="move">
      <div class="title">이동할 주차면 선택</div>
      <div class="move-grid">
        <button
          v-for="spot in movableSpots"
          :key="spot.id"
          class="tile"
          :class="[
            spot.id === (carView.spot_id ?? carView.spot) ? 'is-current'
            : spot.occupied ? 'is-occupied'
            : 'is-available'
          ]"
          :disabled="spot.occupied && spot.id !== (carView.spot_id ?? carView.spot)"
          @click="handleMoveClick(spot)"
        >
          {{ spot.spot_code }}
        </button>
      </div>
    </div>
  </div>

  <div v-else class="placeholder">
    🚘 차량을 선택해주세요
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import axios from 'axios'
import { useParkingStore } from '@/stores/parkingStore'

const store = useParkingStore()
const showMoveTargets = ref(false)
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'
const blockCodes = ['ENTRY', 'EXIT']

/* 선택 차량 뷰 모델 보강 */
const carView = computed(() => {
  const c = store.selectedCar
  if (!c) return null

  // 시간 보강
  let entry_date = c.entry_date || ''
  let entry_time = c.entry_time || c.entry_hhmm || ''
  const created = c.created_at
  if ((!entry_date || !entry_time) && typeof created === 'string' && created) {
    const [datePart, timeRaw] = created.split(/[ T]/)
    if (!entry_date) entry_date = datePart || ''
    if (!entry_time) entry_time = (timeRaw || '').slice(0, 5)
  }

  // 스팟 보강
  let spot_code = c.spot_code || c.spot || ''
  const spot_id = c.spot_id ?? c.spot ?? null
  if (!spot_code && spot_id != null) {
    const hit = store.spots.find(s => s.id === Number(spot_id))
    if (hit) spot_code = hit.spot_code
  }

  return {
    ...c,
    entry_date,
    entry_time,
    spot_id: spot_id != null ? Number(spot_id) : null,
    spot_code,
  }
})

/* 커밋 직후 날짜/시간 보강용 재조회 */
let refetchedOnce = false
const ensureEntryFields = async () => {
  const c = store.selectedCar
  if (!c || refetchedOnce) return
  const need =
    (!c.entry_date || !c.entry_time) &&
    !(typeof c.created_at === 'string' && c.created_at.length >= 16)
  if (!need) return

  try {
    await store.fetchCars()
    const fresh = store.cars.find(x => x.car_number === c.car_number)
    if (fresh) {
      const entry_date =
        fresh.entry_date ||
        (fresh.created_at ? fresh.created_at.split(' ')[0] : '')
      const entry_time =
        fresh.entry_time ||
        (fresh.created_at ? fresh.created_at.split(' ')[1].slice(0, 5) : '')
      store.selectCar({
        ...c,
        created_at: fresh.created_at ?? c.created_at,
        entry_date,
        entry_time,
        spot_id: fresh.spot_id ?? c.spot_id ?? null,
        spot_code: fresh.spot_code ?? c.spot_code ?? '',
      })
      refetchedOnce = true
    }
  } catch (error) {
    console.log(error)
  }
}

watch(() => store.selectedCar, () => {
  refetchedOnce = false
  ensureEntryFields()
}, { immediate: true })

/* 출차 요청 */
const exitCar = async () => {
  try {
    const { data } = await axios.post(`${API_BASE_URL}/parking/exit`, {
      car_number: carView.value.car_number,
      // plan_key: 'exit_line1',
      plan_key: "exit_b2_with_reloc_c2_to_c3",
    })
    if (data.success) {
      store.selectCar(null)
    } else {
      console.error('[출차 실패]', data.error)
    }
  } catch (err) {
    console.error('[출차 요청 실패]', err)
  }
}

/* 이동 클릭 */
const handleMoveClick = (spot) => {
  if (blockCodes.includes((spot.spot_code || '').toUpperCase())) return
  const currentId = carView.value.spot_id ?? carView.value.spot
  if (spot.id === currentId || spot.occupied) return
  moveCar(spot.id)
}

/* 주차면 이동 */
const moveCar = async (targetSpotId) => {
  try {
    await axios.post(`${API_BASE_URL}/parking/move`, {
      car_number: carView.value.car_number,
      current_spot: carView.value.spot_id,
      target_spot: targetSpotId,
    })
    showMoveTargets.value = false
    // 소켓 플랜 재생으로 상태가 갱신되지만, 선택 상태는 해제
    store.selectCar(null)
  } catch (err) {
    const msg = err?.response?.data?.error || err?.message || '이동 요청 실패'
    console.error('[이동 요청 실패]', msg, err?.response?.data)
    alert(`이동 요청 실패: ${msg}`)
  }
}

const movableSpots = computed(() =>
  (store.spots || []).filter(s => !blockCodes.includes((s.spot_code || '').toUpperCase()))
)
</script>

<style scoped>
/* 이하 동일 (원본 유지) */
:global(:root){
  --green:#38d9a9;
  --red:#fa5252;
  --gray:#909090;
  --ink:#212529;
}

.card{background:#fff;border:1px solid #e9ecef;border-radius:12px;padding:16px;}
.card-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;}
.title{font-weight:700;font-size:15px;}
.ghost{background:transparent;border:none;color:#868e96;cursor:pointer}

.info{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:6px;}
.info>div{background:#f8f9fa;border:1px solid #f1f3f5;border-radius:10px;padding:10px 12px;font-size:13px;display:flex;flex-direction:column;gap:4px}
.info strong{color:#495057;font-weight:600}

.btns{display:flex;gap:10px;margin-top:12px}
.btn{flex:1;min-width:0;border:none;border-radius:10px;padding:12px 14px;font-weight:700;cursor:pointer;font-size:14px}
.btn--move{background:#e7f5ff;border:1px solid #d0ebff;color:#1c7ed6}
.btn--exit{background:#fff5f5;border:1px solid #ffc9c9;color:#e03131}

.move{margin-top:12px}
.move-title{font-size:13px;margin-bottom:8px;color:#495057}

.move-grid{
  display:grid;
  grid-template-columns:repeat(3, minmax(140px, 1fr));
  gap:12px;
  max-width:780px;
  margin:8px auto 0;
}

.tile{
  border-radius:12px;
  border:1px solid #e9ecef;
  padding:10px;
  aspect-ratio:2.8/1;
  display:flex;align-items:center;justify-content:center;
  font-weight:700;
  transition:transform .05s ease, opacity .2s ease, box-shadow .2s ease;
  outline:none;
  background:#fff;
  color:#111;
}
.tile:focus-visible{box-shadow:0 0 0 3px rgba(52,152,219,.25)}
.tile.available,.tile.is-available{background:var(--green);color:#fff}
.tile.current,.tile.is-current{background:var(--red);color:#fff}
.tile.occupied,.tile.is-occupied{background:var(--gray);color:#f1f3f5}
.tile:disabled{background:var(--gray);color:#f1f3f5;cursor:not-allowed;opacity:.9}
.tile:not(:disabled):hover{transform:translateY(-1px)}

.placeholder{
  border:1px dashed #d1d5db;border-radius:12px;padding:24px;margin-top:16px;
  text-align:center;color:#9ca3af;font-size:15px;background-color:#f9fafb
}

@media (max-width:1120px){ .info{grid-template-columns:1fr} }
@media (max-width:820px){ .move-grid{grid-template-columns:repeat(2, minmax(140px,1fr));max-width:520px} }
@media (max-width:560px){ .move-grid{grid-template-columns:1fr;max-width:360px} }
</style>
