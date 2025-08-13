<!-- src/components/MainSubsection.vue -->
<template>
  <section class="main" :class="{ 'has-alert': showAlert }">
    <!-- 알림 배너 -->
    <div v-if="showAlert" class="alert-box">{{ alertMessage }}</div>

    <div class="card">
      <div class="card-head">
        <div class="title">주차장 평면도</div>
        <div class="legend">
          <span class="dot red"></span>주차중
          <span class="dot green"></span>빈자리
          <span class="dot purple"></span>로봇위치
          <span class="legend-current">
            로봇 현재 위치: <strong>{{ store.robotSpotCode ? store.robotSpotCode : '—' }}</strong>
          </span>
        </div>
      </div>

      <!-- 주차장 평면도 -->
      <div class="parking-grid">
        <div
          v-for="item in orderedItems"
          :key="item.key || item.code"
          class="cell"
          :class="{
            entry: item.kind==='entry',
            exit:  item.kind==='exit',
            blank: item.kind==='blank',
            occupied: item.kind==='spot' && (
              (item.spot && item.spot.occupied && !isRobotAt(item)) ||
              (store.carryHasCar && !!store.movingCar && store.robotSpotCode === item.code)
            ),
            empty: item.kind==='spot' && (
              (!item.spot || !item.spot.occupied) &&
              !isRobotAt(item) &&
              !(store.carryHasCar && !!store.movingCar && store.robotSpotCode === item.code)
            ),
            robot:
              (item.kind==='spot'  && isRobotAt(item)) ||
              (item.kind==='entry' && robotAt('ENTRY')) ||
              (item.kind==='exit'  && robotAt('EXIT'))
          }"
          @click="handleCellClick(item)"
        >
          <!-- 스팟 셀 -->
          <template v-if="item.kind==='spot'">
            <template v-if="((item.spot && item.spot.occupied && item.spot.car)
                            || (store.carryHasCar && store.movingCar && store.robotSpotCode === item.code)
                            && !(store.carryHasCar && store.carryPickupCode === item.code)
                            )">
              <div class="car">
                {{ (item.spot?.car?.car_number) || store.movingCar?.car_number }}
              </div>
              <div class="time">
                입차 :
                {{ item.spot?.car?.entry_date || (store.movingCar ? '—' : '') }} /
                {{ item.spot?.car?.entry_time || (store.movingCar ? '이동중' : '') }}
              </div>
            </template>
            <template v-else>
              <div class="code">{{ item.code }}</div>
            </template>
          </template>

          <!-- ENTRY/EXIT 라벨 -->
          <template v-else-if="item.kind==='entry'">
            <div class="code">ENTRY</div>
            <div v-if="store.movingCar && store.robotSpotCode === 'ENTRY'" class="car moving">
              {{ store.movingCar.car_number }}
            </div>
          </template>
          <template v-else-if="item.kind==='exit'">
            <div class="code">EXIT</div>
            <div v-if="store.movingCar && store.robotSpotCode === 'EXIT'" class="car moving">
              {{ store.movingCar.car_number }}
            </div>
          </template>
        </div>
      </div>
    </div>

    <!-- 선택 차량 영역 -->
    <SelectedCarBox />
  </section>
</template>

<script setup>
import { onMounted, onUnmounted, ref, computed } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import SelectedCarBox from './SelectedCarBox.vue'
import axios from 'axios'
import { io } from 'socket.io-client'

const store = useParkingStore()
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

/* 로봇 위치 즉시 반영 (최상위 스코프) */
const applyRobotCode = (code) => {
  const c = code ?? null
  // store 상태 업데이트
  if (typeof store.setRobotByCode === 'function') store.setRobotByCode(c)
  // spots 리스트에도 즉시 반영 (DB/소켓이 엇갈려도 일관 표시)
  if (Array.isArray(store.spots)) {
    for (const s of store.spots) {
      if (!s) continue
      s.robot = false
      s.robot_present = false
    }
    if (c) {
      const hit = store.spots.find(s => s?.spot_code === c)
      if (hit) {
        hit.robot = true
        hit.robot_present = true
      }
    }
  }
}

/* 좌표 재생 (프런트 시뮬은 현재 비활성화 상태지만 잔존 유틸은 유지) */
const STEP_DELAY_MS = 900
let playId = 0
let isPlaying = false
const sleep = (ms) => new Promise(r => setTimeout(r, ms))
const cancelPlayback = () => { playId++; isPlaying = false }

async function playCoords(coords) {
  const myId = ++playId
  if (isPlaying) return
  isPlaying = true
  async function postRobot(x, y) {
    try {
      await axios.post(`${API_BASE_URL}/robot/position`, { x, y }, {
        withCredentials: false,
        timeout: 5000,
      })
    } catch (e) {
      console.warn('[robot/position] 1st fail -> retry', e?.code || e?.message)
      await sleep(250)
      try {
        await axios.post(`${API_BASE_URL}/robot/position`, { x, y }, {
          withCredentials: false,
          timeout: 5000,
        })
      } catch (e2) {
        console.error('[robot/position] retry fail, skip step', e2?.code || e2?.message)
      }
    }
  }
  try {
    for (const p of coords || []) {
      if (myId !== playId) break
      await postRobot(p.x, p.y)
      await sleep(STEP_DELAY_MS)
    }
  } finally {
    if (myId === playId) isPlaying = false
  }
}

/* 배너 */
const alertMessage = ref('')
const showAlert = ref(false)
let alertTimer = null
let alertSticky = false

const showBanner = (msg, { sticky = false, timeoutMs = 10000 } = {}) => {
  alertMessage.value = msg
  showAlert.value = true
  alertSticky = sticky
  if (alertTimer) { clearTimeout(alertTimer); alertTimer = null }
  if (!sticky) alertTimer = setTimeout(hideBanner, timeoutMs)
}
const hideBanner = () => {
  showAlert.value = false
  alertMessage.value = ''
  alertSticky = false
  if (alertTimer) { clearTimeout(alertTimer); alertTimer = null }
}

/* 소켓 */
const socket = io('http://i13a207.p.ssafy.io:8000', { transports: ['websocket'] })

// robot_position은 소켓이 진실원천 → DB 재조회로 덮어쓰지 않도록 즉시 반영 + 디바운스
let rpTimer = null
const applyRobotCodeDebounced = (code) => {
  if (rpTimer) clearTimeout(rpTimer)
  rpTimer = setTimeout(() => applyRobotCode(code), 80)
}

onMounted(async () => {
  // robot_position을 가장 먼저 구독 (레이스 방지)
  socket.on('robot_position', async (payload) => {
    // 소켓 페이로드(spot_code)만으로 즉시 반영. DB 재조회로 덮어쓰지 않음
    applyRobotCodeDebounced(payload?.spot_code || store.robotSpotCode || null)

    // 출차 모드에서 "픽업칸에 도달"하면 그때부터 차량을 들고 이동하는 것으로 표시
    if (store.carryMode === 'exit'
        && !store.carryHasCar
        && store.carryPickupCode
        && (store.robotSpotCode === store.carryPickupCode)) {
      store.setCarryHasCar(true)
    }
  })

  // 서버 최신 상태(초기 이벤트 놓침 방지)
  socket.emit('request_update')

  // 초기 데이터 패치
  await Promise.all([
    store.fetchCars(),
    store.fetchSpots(),
    store.fetchLogs(),
    store.fetchRobot?.(),
  ])

  // DB(robot 플래그) 기준으로 최초 로봇 위치 보정
  const firstRobot = (store.spots || []).find(s => s?.robot || s?.robot_present)
  if (firstRobot) {
    if (typeof store.setRobotByCode === 'function') {
      store.setRobotByCode(firstRobot.spot_code)
    }
  }

  // 실제 로봇(또는 시나리오 스크립트)이 좌표를 지속 전송하므로 프런트 폴링은 비활성화
  // store.startRobotPolling?.()

  // ===== 기존 리스너 유지(프런트 재생 비활성화) =====
  socket.on('plan_created', (p) => {
    if (!p?.car_number) return
    if (p.mode === 'entry' && p.spot_code) {
      store.startMovingCar({ car_number: p.car_number, target: p.spot_code, mode: 'entry' })
    } else if (p.mode === 'exit') {
      store.startMovingCar({
        car_number: p.car_number,
        target: p.target_code || 'EXIT',
        mode: 'exit',
        pickup_code: p.spot_code,
      })
      showBanner(`차량 ${p.car_number} 출차 진행중`, { sticky: true })
    } else if (p.mode === 'move') {
      store.startMovingCar({ car_number: p.car_number, target: p.target_code, mode: 'move' })
      showBanner(`차량 ${p.car_number} 이동중 → ${p.target_code}`, { sticky: true })
    }
  })

  socket.on('robot_plan', async (plan) => {
    // 프런트 자체 재생은 사용하지 않음 (실제 로봇/시나리오가 좌표 전송)
    // cancelPlayback()
    // if (plan.mode === 'entry')      await playCoords(plan.path || [])
    // else if (plan.mode === 'exit') { await playCoords(plan.approach || []); await playCoords(plan.exit || []); await playCoords(plan.return || []) }
    // else if (plan.mode === 'move') { await playCoords(plan.approach || []); await playCoords(plan.move || []); await playCoords(plan.return || []) }
  })

  socket.on('entry_committed', async (p) => {
    if (store.movingCar && p?.car_number === store.movingCar.car_number) {
      store.finishMovingCar()
    }
    hideBanner()
    await store.fetchCars(); await store.fetchSpots(); await store.fetchLogs(); await store.fetchRobot?.()
    if (store.selectedCar?.car_number === p?.car_number) {
      const fresh = store.cars.find(x => x.car_number === p.car_number)
      if (fresh) store.selectCar(fresh)
    }
  })

  socket.on('exit_committed', async (p) => {
    if (store.movingCar && p?.car_number === store.movingCar.car_number) {
      store.finishMovingCar()
    }
    store.setCarryHasCar(false)
    if (p?.car_number) showBanner(`차량 ${p.car_number} 출차 완료, 로봇 복귀중`, { sticky: true })
    await store.fetchCars(); await store.fetchSpots(); await store.fetchLogs()
  })

  socket.on('return_committed', async () => {
    hideBanner()
    await store.fetchSpots(); await store.fetchRobot?.()
  })

  socket.on('move_committed', async (p) => {
    if (store.movingCar && p?.car_number === store.movingCar.car_number) {
      store.finishMovingCar()
    }
    store.setCarryHasCar(false)
    await store.fetchCars(); await store.fetchSpots(); await store.fetchLogs()
  })

  socket.on('new_car_detected', async (car) => {
    if (store.movingCar && store.movingCar.car_number === car?.car_number) return
    await store.fetchCars(); await store.fetchSpots(); await store.fetchLogs()
    const normalized =
      store.cars.find(c => c.car_number === car.car_number) || {
        car_number: car.car_number,
        entry_date: car.entry_date || '',
        entry_time: car.entry_time || '',
        spot_code:  car.spot,
        spot_id:    store.spots.find(s => s.spot_code === car.spot)?.id,
        spot:       car.spot,
      }
    store.selectCar(normalized)
    showBanner(`차량 ${normalized.car_number} 자동 입차 감지 (${normalized.spot_code || normalized.spot || '미지정'})`, { sticky: false, timeoutMs: 10000 })
  })

  // ✅ 커밋 직후 공통 재조회 트리거(state_changed)
  socket.on('state_changed', async () => {
    await store.fetchCars()
    await store.fetchSpots()
    await store.fetchLogs()
    await store.fetchRobot?.()
  })

  // ✅ (선택) 서버가 push로 내려주는 페이로드도 바로 반영하면 더 부드러움
  socket.on('update_spots', (payload) => {
    if (payload?.spots) {
      if (typeof store.setSpots === 'function') store.setSpots(payload.spots)
      else store.spots = payload.spots
    }
  })
  socket.on('update_cars', (payload) => {
    if (payload?.cars) {
      if (typeof store.setCars === 'function') store.setCars(payload.cars)
      else store.cars = payload.cars
    }
  })
  socket.on('update_logs', (logs) => {
    if (typeof store.setLogs === 'function') store.setLogs(logs)
    else store.logs = logs
  })

  socket.on('connect_error', (err) => console.error('[SocketIO] 연결 오류', err))
})

onUnmounted(() => {
  cancelPlayback()
  // store.stopRobotPolling?.()  // 폴링 비활성화 상태
  store.fetchRobot?.()
  hideBanner()
})

/* 렌더링 배치 */
const layoutRows = [
  ['ENTRY', 'A1', 'A2', 'A3'],
  ['BLANK', 'B1', 'B2', 'B3'],
  ['EXIT',  'C1', 'C2', 'C3'],
]

// spots를 코드별로 맵핑 + robot_present 보정
const spotByCode = computed(() => {
  const map = {}
  for (const s of (store.spots ?? [])) {
    if (!s) continue
    s.robot_present = s.robot_present ?? s.robot ?? false
    map[s.spot_code] = s
  }
  return map
})

const orderedItems = computed(() =>
  layoutRows.flat().map(code => {
    if (code === 'BLANK') return { kind: 'blank', key: 'blank-' + Math.random() }
    if (code === 'ENTRY') return { kind: 'entry', code: 'ENTRY' }
    if (code === 'EXIT')  return { kind: 'exit',  code: 'EXIT' }
    return { kind: 'spot', code, spot: spotByCode.value[code] }
  })
)

const handleCellClick = (item) => {
  if (item.kind !== 'spot') return
  const s = item.spot
  if (!s) return
  s.occupied && s.car ? store.selectCar(s.car) : store.selectCar(null)
}

// 템플릿 보조 함수들
const isRobotAt = (item) => {
  const s = item.spot
  return !!(s && (s.robot_present || s.robot)) || store.robotSpotCode === item.code
}
const robotAt = (code) => {
  const s = spotByCode.value[code]
  return !!(s && (s.robot_present || s.robot)) || store.robotSpotCode === code
}
</script>

<style scoped>
/* 이하 동일 (원본 유지) */
.main { display: flex; flex-direction: column; gap: 14px; }
.card { background: #fff; border: 1px solid #e9ecef; border-radius: 12px; padding: 14px; }
.card-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
.title { font-weight: 700; font-size: 15px; }
.legend { display: flex; align-items: center; gap: 12px; color:#868e96; font-size: 12px; }
.dot { width:10px; height:10px; border-radius:50%; display:inline-block; margin-right:4px; }
.dot.red { background:#fa5252; }
.dot.green { background:#40c057; }

.parking-grid {
  display:grid;
  grid-template-columns: repeat(4, 1fr);
  gap:12px;
  max-width:780px;
  margin:8px auto 0;
}

.cell {
  border-radius: 12px;
  border: 1px solid #e9ecef;
  padding: 10px;
  aspect-ratio: 2.8 / 1;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  user-select: none; transition: transform .05s ease;
}
.cell:hover { transform: translateY(-1px); }

.cell.empty { background: #38d9a9; color:#fff; }
.cell.occupied { background: #fa5252; color:#fff; }

.cell.entry, .cell.exit { background: #38d9a9; color: #fff; }
.cell.blank { background: transparent; border-color: transparent; pointer-events: none; }

.code { font-weight: 700; font-size: 18px; letter-spacing: .3px; }
.car { font-weight: 700; font-size: 16px; }
.car.moving { opacity: .95; font-weight: 800; }
.time { font-size: 12px; opacity: .9; margin-top: 2px; }

.alert-box {
  background: #e7f5ff;
  border: 2px solid #1c7ed6; 
  color: #1864ab;
  padding: 14px 16px;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(24, 100, 171, 0.25); 
  text-align: center;
  animation: alertPulse 1.5s ease-in-out infinite; 
}

@media (max-width: 1120px) { .parking-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 640px) { .parking-grid { grid-template-columns: 1fr; } }

.time { font-size: 12px; opacity: .9; margin-top: 2px; line-height: 1.2; white-space: pre-line; }

.dot.purple { background:#8e44ad; }
.legend-current { margin-left: 8px; color:#495057; }
.legend-current strong { margin-left:  4px; color:#8e44ad; }

.cell.robot { background: #8e44ad; color: #fff; box-shadow: inset 0 0 0 3px rgba(142, 68, 173, 0.25); }

@keyframes robotPulse {
  0% { box-shadow: inset 0 0 0 0 rgba(142, 68, 173, 0.30); }
  50% { box-shadow: inset 0 0 0 6px rgba(142, 68, 173, 0.12); }
  100% { box-shadow: inset 0 0 0 0 rgba(142, 68, 173, 0.30); }
}

@keyframes alertPulse {
  0% { transform: scale(1); box-shadow: 0 2px 8px rgba(24, 100, 171, 0.25); }
  50% { transform: scale(1.02); box-shadow: 0 4px 12px rgba(24, 100, 171, 0.35); }
  100% { transform: scale(1); box-shadow: 0 2px 8px rgba(24, 100, 171, 0.25); }
}

@media (prefers-reduced-motion: reduce) {
  .alert-box { animation: none; }
}

@media (max-width: 768px) {
  .alert-box {
    position: fixed;
    top: env(safe-area-inset-top, 0);
    left: 0;
    right: 0;
    width: 100%;
    margin: 0;
    border-radius: 0;
    border-right: 0;
    border-top: 0;
    border-bottom-width: 2px;
    z-index: 9999;
  }
  .main.has-alert {
    padding-top: calc(56px + env(safe-area-inset-top, 0));
  }
}
</style>
