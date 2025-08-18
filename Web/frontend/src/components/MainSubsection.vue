<!-- src/components/MainSubsection.vue -->
<template>
  <section class="main" :class="{ 'has-alert': showAlert }">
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

    <SelectedCarBox />
  </section>
</template>

<!-- <script setup>
import { onMounted, onUnmounted, ref, computed } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import SelectedCarBox from './SelectedCarBox.vue'
import axios from 'axios'
import { io } from 'socket.io-client'

const store = useParkingStore()
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

const applyRobotCode = (code) => {
  const c = code ?? null
  if (typeof store.setRobotByCode === 'function') store.setRobotByCode(c)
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
        withCredentials: false, timeout: 5000,
      })
    } catch (e) {
      await sleep(250)
      try {
        await axios.post(`${API_BASE_URL}/robot/position`, { x, y }, {
          withCredentials: false, timeout: 5000,
        })
      } catch (e2) {}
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
let rpTimer = null
const applyRobotCodeDebounced = (code) => {
  if (rpTimer) clearTimeout(rpTimer)
  rpTimer = setTimeout(() => applyRobotCode(code), 80)
}

onMounted(async () => {
  socket.on('robot_position', async (payload) => {
    applyRobotCodeDebounced(payload?.spot_code || store.robotSpotCode || null)
  })
  socket.emit('request_update')
  await Promise.all([
    store.fetchCars(),
    store.fetchSpots(),
    store.fetchLogs(),
    store.fetchRobot?.(),
  ])
  const firstRobot = (store.spots || []).find(s => s?.robot || s?.robot_present)
  if (firstRobot) {
    if (typeof store.setRobotByCode === 'function') {
      store.setRobotByCode(firstRobot.spot_code)
    }
  }

  socket.on('plan_created', (p) => {
    if (!p?.car_number) return
    if (p.mode === 'entry' && p.spot_code) {
      store.startMovingCar({ car_number: p.car_number, target: p.spot_code, mode: 'entry' })
    } else if (p.mode === 'exit') {
      store.startMovingCar({
        car_number: p.car_number, target: p.target_code || 'EXIT', mode: 'exit',
      })
      showBanner(`차량 ${p.car_number} 출차 진행중`, { sticky: true })
    } else if (p.mode === 'move') {
      store.startMovingCar({ car_number: p.car_number, target: p.target_code, mode: 'move' })
      showBanner(`차량 ${p.car_number} 이동중 → ${p.target_code}`, { sticky: true })
    }
  })

  socket.on('robot_plan', async (plan) => { /* 좌표재생 비활성화 */ })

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

  socket.on('state_changed', async () => {
    await store.fetchCars()
    await store.fetchSpots()
    await store.fetchLogs()
    await store.fetchRobot?.()
  })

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
  store.fetchRobot?.()
  hideBanner()
})

const layoutRows = [
  ['ENTRY', 'A1', 'A2', 'A3'],
  ['BLANK', 'B1', 'B2', 'B3'],
  ['EXIT',  'C1', 'C2', 'C3'],
]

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

const isRobotAt = (item) => {
  const s = item.spot
  return !!(s && (s.robot_present || s.robot)) || store.robotSpotCode === item.code
}
const robotAt = (code) => {
  const s = spotByCode.value[code]
  return !!(s && (s.robot_present || s.robot)) || store.robotSpotCode === code
}
</script> -->
<script setup>
import { onMounted, onUnmounted, ref, computed } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import SelectedCarBox from './SelectedCarBox.vue'
import { io } from 'socket.io-client'
import axios from 'axios'

const store = useParkingStore()
const socket = io('http://i13a207.p.ssafy.io:8000', { transports: ['websocket'] })
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

/* ─────────────────────────────────────────────
   로봇 위치 적용 헬퍼 (화면 렌더 트리거)
   ───────────────────────────────────────────── */
const applyRobotCode = (code) => {
  const c = code ?? null
  if (typeof store.setRobotByCode === 'function') store.setRobotByCode(c)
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

/* ─────────────────────────────────────────────
   배너 UI
   ───────────────────────────────────────────── */
const alertMessage = ref('')
const showAlert = ref(false)
let alertTimer = null

const showBanner = (msg, { sticky = false, timeoutMs = 10000 } = {}) => {
  alertMessage.value = msg
  showAlert.value = true
  if (alertTimer) { clearTimeout(alertTimer); alertTimer = null }
  if (!sticky) alertTimer = setTimeout(() => hideBanner(), timeoutMs)
}
const hideBanner = () => {
  showAlert.value = false
  alertMessage.value = ''
  if (alertTimer) { clearTimeout(alertTimer); alertTimer = null }
}

/* ─────────────────────────────────────────────
   2초 간격 플랜 플레이어 + 커밋(백엔드 확정)
   ───────────────────────────────────────────── */
const STEP_MS = 3000
let planRunId = 0
let isRunning = false

const sleep = (ms) => new Promise(res => setTimeout(res, ms))

const cancelPlan = () => { planRunId++; isRunning = false }

/** robot_plan payload → spot_code 시퀀스로 평탄화 */
const flattenPlanToCodes = (plan) => {
  if (!plan || !plan.mode) return []
  const extract = (arr) => (Array.isArray(arr) ? arr.map(p => p?.spot_code).filter(Boolean) : [])
  const mode = String(plan.mode).toLowerCase()
  if (mode === 'entry') {
    // {"path":[{x,y,spot_code}...]}
    return extract(plan.path)
  } else if (mode === 'exit') {
    // {"approach":[...], "exit":[...], "return":[...]}
    return [...extract(plan.approach), ...extract(plan.exit), ...extract(plan.return)]
  } else if (mode === 'move') {
    // {"approach":[...], "move":[...], "return":[...]?}
    return [...extract(plan.approach), ...extract(plan.move), ...extract(plan.return)]
  }
  return []
}

/** 시퀀스를 2초 간격으로 재생하면서 각 칸마다 DB 커밋 트리거 */
async function playPlan(seqCodes) {
  const myId = ++planRunId
  isRunning = true
  const seq = (seqCodes || []).filter(Boolean)
  for (let i = 0; i < seq.length; i++) {
    if (myId !== planRunId) break
    const code = seq[i]

    // 1) 화면 먼저 반영
    applyRobotCode(code)

    // 2) DB 커밋 트리거 (spot_code 기준, 백엔드가 상태머신/커밋/브로드캐스트 실행)
    try {
      await axios.post(`${API_BASE_URL}/robot/mark-spot`, { spot_code: code }, { timeout: 5000 })
    } catch (_e) {
      // 네트워크 일시 오류시 다음 스텝 진행 (백엔드 재시도 경로: 다음 스텝 성공/커밋시 정합성 확보)
    }

    // 3) 다음 스텝까지 대기
    if (i < seq.length - 1) await sleep(STEP_MS)
  }
  if (myId === planRunId) isRunning = false
}

/* ─────────────────────────────────────────────
   소켓 바인딩
   ───────────────────────────────────────────── */
onMounted(async () => {
  // 플랜 기반 렌더링이므로 실시간 위치 이벤트는 무시
  socket.on('robot_position', () => { /* ignore live pos; we drive by plan */ })

  socket.emit('request_update')

  await Promise.all([
    store.fetchCars(),
    store.fetchSpots(),
    store.fetchLogs(),
    store.fetchRobot?.(),
  ])

  // 서버에 저장된 로봇 마킹이 있으면 1회 반영
  const firstRobot = (store.spots || []).find(s => s?.robot || s?.robot_present)
  if (firstRobot && typeof store.setRobotByCode === 'function') {
    store.setRobotByCode(firstRobot.spot_code)
    applyRobotCode(firstRobot.spot_code)
  }

  // 플랜 수신 시: 시퀀스로 변환하고 2초 간격 재생(+커밋)
  socket.on('robot_plan', (plan) => {
    const seq = flattenPlanToCodes(plan)
    cancelPlan()
    if (seq.length) playPlan(seq)

    const mode = String(plan?.mode || '').toLowerCase()
    if (mode === 'entry' && plan?.car_number) {
      showBanner(`차량 ${plan.car_number} 입차 경로 재생`, { sticky: false, timeoutMs: 4000 })
    } else if (mode === 'exit' && plan?.car_number) {
      showBanner(`차량 ${plan.car_number} 출차 경로 재생`, { sticky: true })
    } else if (mode === 'move' && plan?.car_number) {
      showBanner(`차량 ${plan.car_number} 이동 경로 재생`, { sticky: true })
    }
  })

  // 계획 알림: UI 상태만
  socket.on('plan_created', (p) => {
    if (!p?.car_number) return
    if (p.mode === 'entry' && p.spot_code) {
      store.startMovingCar({ car_number: p.car_number, target: p.spot_code, mode: 'entry' })
    } else if (p.mode === 'exit') {
      store.startMovingCar({ car_number: p.car_number, target: p.target_code || 'EXIT', mode: 'exit' })
    } else if (p.mode === 'move') {
      store.startMovingCar({ car_number: p.car_number, target: p.target_code, mode: 'move' })
    }
  })

  // 커밋 이벤트 수신 시: 재생 종료 + 최종 보정
  socket.on('entry_committed', async (p) => {
    cancelPlan()
    if (store.movingCar && p?.car_number === store.movingCar.car_number) store.finishMovingCar()
    if (p?.spot_code) applyRobotCode(p.spot_code)
    hideBanner()
    await store.fetchCars(); await store.fetchSpots(); await store.fetchLogs(); await store.fetchRobot?.()
    if (store.selectedCar?.car_number === p?.car_number) {
      const fresh = store.cars.find(x => x.car_number === p.car_number)
      if (fresh) store.selectCar(fresh)
    }
  })
  socket.on('move_committed', async (p) => {
    cancelPlan()
    if (store.movingCar && p?.car_number === store.movingCar.car_number) store.finishMovingCar()
    store.setCarryHasCar(false)
    if (p?.target_code) applyRobotCode(p.target_code)
    await store.fetchCars(); await store.fetchSpots(); await store.fetchLogs()
  })
  socket.on('exit_committed', async (p) => {
    cancelPlan()
    if (store.movingCar && p?.car_number === store.movingCar.car_number) store.finishMovingCar()
    store.setCarryHasCar(false)
    if (p?.car_number) showBanner(`차량 ${p.car_number} 출차 완료, 로봇 복귀중`, { sticky: true })
    applyRobotCode('EXIT')
    await store.fetchCars(); await store.fetchSpots(); await store.fetchLogs()
  })
  socket.on('return_committed', async () => {
    cancelPlan()
    hideBanner()
    applyRobotCode('ENTRY')
    await store.fetchSpots(); await store.fetchRobot?.()
  })

  // 기타 동기화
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

  socket.on('state_changed', async () => {
    await store.fetchCars()
    await store.fetchSpots()
    await store.fetchLogs()
    await store.fetchRobot?.()
  })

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
  cancelPlan()
  hideBanner()
})

/* ─────────────────────────────────────────────
   렌더링용 계산 프로퍼티/헬퍼
   ───────────────────────────────────────────── */
const layoutRows = [
  ['ENTRY', 'A1', 'A2', 'A3'],
  ['BLANK', 'B1', 'B2', 'B3'],
  ['EXIT',  'C1', 'C2', 'C3'],
]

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
.main { display: flex; flex-direction: column; gap: 16px; }

.card { 
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 16px; box-shadow: var(--shadow-sm);
}
.card-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; gap: 12px; flex-wrap: wrap; }
.title { font-weight: 700; font-size: 16px; color: var(--text); }

/* 범례 */
.legend { display: flex; align-items: center; gap: 12px; color: var(--muted); font-size: 12px; }
.dot { width:10px; height:10px; border-radius:50%; display:inline-block; margin-right:4px; }
.dot.red { background: var(--danger); }
.dot.green { background: var(--success); }
.dot.purple { background: var(--purple); }
.legend-current { margin-left: 8px; color: var(--text); }
.legend-current strong { margin-left: 4px; color: var(--purple); }

/* 그리드 */
.parking-grid {
  display:grid;
  grid-template-columns: repeat(4, 1fr);
  gap:12px;
  max-width:780px;
  margin:8px auto 0;
}

.cell {
  border-radius: 14px;
  border: 1px solid var(--border);
  padding: 10px;
  aspect-ratio: 2.8 / 1;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  user-select: none; transition: transform .08s ease, box-shadow .2s ease;
  box-shadow: var(--shadow-xs);
}
.cell:hover { transform: translateY(-1px); box-shadow: var(--shadow-sm); }

.cell.empty { background: var(--success); color:#fff; }
.cell.occupied { background: var(--danger); color:#fff; }

.cell.entry, .cell.exit { background: #97a09d; color: #fff; }
.cell.blank { background: transparent; border-color: transparent; pointer-events: none; }

.cell.robot {
  background: var(--purple);
  color: #fff; 
  box-shadow: inset 0 0 0 3px rgba(142, 68, 173, 0.25);
  animation: robotPulse 2.2s ease-in-out infinite;
}

.code { font-weight: 800; font-size: 18px; letter-spacing: .3px; }
.car { font-weight: 700; font-size: 16px; }
.car.moving { opacity: .95; font-weight: 800; }
.time { font-size: 12px; opacity: .9; margin-top: 2px; line-height: 1.2; white-space: pre-line; }

/* 알림 배너 */
.alert-box {
  background: #e7f5ff;
  border: 2px solid var(--brand); 
  color: #1864ab;
  padding: 14px 16px;
  border-radius: var(--radius);
  font-size: 15px;
  font-weight: 600;
  box-shadow: var(--shadow-sm);
  text-align: center;
  animation: alertPulse 1.5s ease-in-out infinite; 
}

@media (max-width: 1120px) { .parking-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 640px) { .parking-grid { grid-template-columns: 1fr; } }

@keyframes robotPulse {
  0% { box-shadow: inset 0 0 0 0 rgba(142, 68, 173, 0.30); }
  50% { box-shadow: inset 0 0 0 6px rgba(142, 68, 173, 0.12); }
  100% { box-shadow: inset 0 0 0 0 rgba(142, 68, 173, 0.30); }
}
@keyframes alertPulse {
  0% { transform: scale(1); box-shadow: var(--shadow-sm); }
  50% { transform: scale(1.02); box-shadow: var(--shadow-md); }
  100% { transform: scale(1); box-shadow: var(--shadow-sm); }
}

@media (prefers-reduced-motion: reduce) {
  .alert-box { animation: none; }
}

@media (max-width: 768px) {
  .alert-box {
    position: fixed;
    top: env(safe-area-inset-top, 0);
    left: 0; right: 0;
    width: 100%;
    margin: 0;
    border-radius: 0;
    border-right: 0;
    border-top: 0;
    border-bottom-width: 2px;
    z-index: 9999;
  }
  .main.has-alert { padding-top: calc(56px + env(safe-area-inset-top, 0)); }
}
</style>
