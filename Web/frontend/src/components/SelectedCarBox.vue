<<<<<<< HEAD
<!-- src/components/SelectedCarBox.vue -->
<template>
  <div class="card" v-if="store.selectedCar">
    <div class="card-head">
      <div class="title">선택된 차량 정보</div>
      <button class="ghost" @click="store.selectCar(null)">해제 ✕</button>
    </div>

    <div class="info">
      <div><strong>차량번호</strong><span>{{ store.selectedCar.car_number }}</span></div>
      <div><strong>입차시간</strong><span>{{ store.selectedCar.entry_date }} / {{ store.selectedCar.entry_time }}</span></div>
      <div><strong>주차위치</strong><span>{{ store.selectedCar.spot_code }}</span></div>
    </div>

    <div class="btns">
      <button class="btn btn--move" @click="showMoveTargets = !showMoveTargets">⚙️ 주차면 이동</button>
      <button class="btn btn--exit" @click="exitCar">🚗 출차 요청</button>
    </div>

    <div v-if="showMoveTargets" class="move">
      <div class="title">이동할 주차면 선택</div>
        <div class="move-grid">
          <button
            v-for="spot in store.spots"
            :key="spot.id"
            class="tile"
            :class="[
              spot.id === (store.selectedCar.spot_id ?? store.selectedCar.spot) ? 'is-current'
              : spot.occupied ? 'is-occupied'
              : 'is-available'
            ]"
            :disabled="spot.occupied && spot.id !== (store.selectedCar.spot_id ?? store.selectedCar.spot)"
            @click="handleMoveClick(spot)"
          >
            {{ spot.spot_code }}
          </button>
        </div>
    </div>
  </div>

  <div v-else class="placeholder">
=======
<template>
  <div v-if="store.selectedCar" class="selected-car-box">
    <div class="box-title">선택된 차량 정보</div>
    <div class="car-detail">
      <div><strong>차량번호:</strong> {{ store.selectedCar.car_number }}</div>
      <div><strong>차종:</strong> {{ store.selectedCar.car_type }}</div>
      <div><strong>입차시간:</strong> {{ store.selectedCar.entry_time }}</div>
      <div><strong>주차위치:</strong> {{ store.selectedCar.spot }}</div>
    </div>

    <div class="button-group">
      <button class="btn move" @click="showMoveTargets = !showMoveTargets">⚙️ 주차면 이동</button>
      <button class="btn exit" @click="exitCar">🚗 출차 요청</button>
    </div>

    <!-- 🔽 주차면 이동 선택 영역 -->
    <div v-if="showMoveTargets" class="move-target-container">
      <div class="move-title">이동할 주차면을 선택하세요:</div>
      <div class="move-target-grid">
        <div
          v-for="spot in emptySpots"
          :key="spot.id"
          class="move-target-item"
          @click="moveCar(spot.id)"
        >
          {{ spot.id }}
        </div>
      </div>
    </div>
  </div>

  <div v-else class="no-car-selected">
>>>>>>> a7cc522 (update:폴더수정)
    🚘 차량을 선택해주세요
  </div>
</template>

<<<<<<< HEAD

<script setup>
import { ref } from 'vue'
=======
<script setup>
import { ref, computed } from 'vue'
>>>>>>> a7cc522 (update:폴더수정)
import axios from 'axios'
import { useParkingStore } from '@/stores/parkingStore'

const store = useParkingStore()
const showMoveTargets = ref(false)
<<<<<<< HEAD
<<<<<<< HEAD
<<<<<<< HEAD
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'
=======
// const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

const API_BASE_URL = 'http://localhost:8000'
>>>>>>> 5257190 (local 개발환경 구성)
=======
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

// const API_BASE_URL = 'http://localhost:8000'
>>>>>>> 059d8fb (Front build)

// 출차 요청
const exitCar = async () => {
  try {
    const res = await axios.post(`${API_BASE_URL}/parking/exit`, {
      car_number: store.selectedCar.car_number,   // ✅ spot 관련 필드 제거
    })
    if (res.data.success) {
      alert('출차 요청 성공')
      store.fetchCars()
      store.fetchSpots()
      store.fetchLogs()
      store.selectCar(null)
    } else {
      alert(`출차 실패: ${res.data.error || '알 수 없음'}`)
    }
  } catch (err) {
    console.error('[출차 요청 실패]', err)
    alert('출차 요청 실패: 서버에 연결할 수 없습니다.')
  }
}

// 이동 클릭 핸들러
const handleMoveClick = (spot) => {
  if (spot.id === store.selectedCar.spot || spot.occupied) return
  moveCar(spot.id)
}

// 주차면 이동
const moveCar = async (targetSpotId) => {
  try {
    const res = await axios.post(`${API_BASE_URL}/parking/move`, {
      car_number: store.selectedCar.car_number,
      current_spot: store.selectedCar.spot_id, 
      target_spot: targetSpotId                  
    })
    alert(`이동 요청 전송 완료`)
    showMoveTargets.value = false

    await Promise.all([
      store.fetchCars(), 
      store.fetchSpots(), 
      store.fetchLogs()
    ])

    store.selectCar(null)
    
=======

const emptySpots = computed(() =>
  store.spots.filter(s => !s.occupied && s.id !== store.selectedCar.spot)
)

const API_BASE_URL = 'http://localhost:8000'

// 🚗 출차 요청
const exitCar = async () => {
  try {
    const res = await axios.post(`${API_BASE_URL}/parking/exit`, {
      car_number: store.selectedCar.car_number,
      spot: store.selectedCar.spot
    })
    console.log('[출차 응답]', res.data)
    alert('출차 요청이 전송되었습니다.')
  } catch (err) {
    console.error('[출차 요청 실패]', err)
    alert('출차 요청 실패')
  }
}

// ⚙️ 주차면 이동
const moveCar = async (targetSpot) => {
  try {
    const res = await axios.post(`${API_BASE_URL}/parking/move`, {
      car_number: store.selectedCar.car_number,
      current_spot: store.selectedCar.spot,
      target_spot: targetSpot
    })
    console.log('[이동 응답]', res.data)
    alert(`이동 요청 전송 완료 → ${targetSpot}`)
    showMoveTargets.value = false
>>>>>>> a7cc522 (update:폴더수정)
  } catch (err) {
    console.error('[이동 요청 실패]', err)
    alert('이동 요청 실패')
  }
}
</script>

<style scoped>
<<<<<<< HEAD
/* ─────────────────────────────────────────
   전역 색상 토큰: scoped에서도 적용되게 전역화
   ───────────────────────────────────────── */
:global(:root){
  --green:#38d9a9;   /* 이동 가능 */
  --red:#fa5252;     /* 내 자리 */
  --gray:#909090;    /* 타인 점유(불 꺼진 느낌) */
  --ink:#212529;
}

/* 카드 기본 */
.card{background:#fff;border:1px solid #e9ecef;border-radius:12px;padding:16px;}
.card-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;}
.title{font-weight:700;font-size:15px;}
.ghost{background:transparent;border:none;color:#868e96;cursor:pointer}

/* 정보 3등분 */
.info{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:6px;}
.info>div{background:#f8f9fa;border:1px solid #f1f3f5;border-radius:10px;padding:10px 12px;font-size:13px;display:flex;flex-direction:column;gap:4px}
.info strong{color:#495057;font-weight:600}

/* 동일 크기 버튼 */
.btns{display:flex;gap:10px;margin-top:12px}
.btn{flex:1;min-width:0;border:none;border-radius:10px;padding:12px 14px;font-weight:700;cursor:pointer;font-size:14px}
.btn--move{background:#e7f5ff;border:1px solid #d0ebff;color:#1c7ed6}
.btn--exit{background:#fff5f5;border:1px solid #ffc9c9;color:#e03131}

/* ===== 이동용 그리드 ===== */
.move{margin-top:12px}
.move-title{font-size:13px;margin-bottom:8px;color:#495057}

/* 가운데 정렬 + 3×3 */
.move-grid{
  display:grid;
  grid-template-columns:repeat(3, minmax(140px, 1fr));
  gap:12px;
  max-width:780px;
  margin:8px auto 0; /* 가운데 정렬 */
}

/* 타일 공통 */
.tile{
  border-radius:12px;
  border:1px solid #e9ecef;
  padding:10px;
  aspect-ratio:2.8/1;
  display:flex;align-items:center;justify-content:center;
  font-weight:700;
  transition:transform .05s ease, opacity .2s ease, box-shadow .2s ease;
  outline:none;
  background:#fff; /* 안전한 기본값 */
  color:#111;
}

/* 접근성 포커스 */
.tile:focus-visible{box-shadow:0 0 0 3px rgba(52,152,219,.25)}

/* 상태별 색상 (둘 다 지원: .available / .is-available 등) */
.tile.available,.tile.is-available{background:var(--green);color:#fff}
.tile.current,.tile.is-current{background:var(--red);color:#fff}
.tile.occupied,.tile.is-occupied{background:var(--gray);color:#f1f3f5}

/* disabled도 회색 처리(타인이 점유한 칸) */
.tile:disabled{background:var(--gray);color:#f1f3f5;cursor:not-allowed;opacity:.9}

.tile:not(:disabled):hover{transform:translateY(-1px)}

/* 선택 안 된 상태 placeholder */
.placeholder{
  border:1px dashed #d1d5db;border-radius:12px;padding:24px;margin-top:16px;
  text-align:center;color:#9ca3af;font-size:15px;background-color:#f9fafb
}

/* 반응형 */
@media (max-width:1120px){ .info{grid-template-columns:1fr} }
@media (max-width:820px){ .move-grid{grid-template-columns:repeat(2, minmax(140px,1fr));max-width:520px} }
@media (max-width:560px){ .move-grid{grid-template-columns:1fr;max-width:360px} }
=======
.selected-car-box {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #dee2e6;
}

.box-title {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 12px;
}

.car-detail {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 15px;
  margin-bottom: 20px;
}

.button-group {
  display: flex;
  gap: 12px;
}

.btn {
  padding: 10px 16px;
  border-radius: 6px;
  border: none;
  color: white;
  font-weight: bold;
  cursor: pointer;
  font-size: 14px;
}

.btn.move {
  background: #228be6;
}

.btn.exit {
  background: #fa5252;
}

.no-car-selected {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #dee2e6;
  margin-top: 24px;
  font-style: italic;
  color: #868e96;
  font-size: 14px;
}

/* 🔽 이동 대상 선택 영역 스타일 */
.move-target-container {
  margin-top: 20px;
  background: #f1f3f5;
  border-radius: 8px;
  padding: 12px;
}

.move-title {
  font-weight: bold;
  margin-bottom: 8px;
  font-size: 14px;
}

.move-target-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.move-target-item {
  background: #40c057;
  color: white;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: bold;
  min-width: 50px;
  text-align: center;
  transition: background 0.2s ease;
}

.move-target-item:hover {
  background: #2f9e44;
}
>>>>>>> a7cc522 (update:폴더수정)
</style>
