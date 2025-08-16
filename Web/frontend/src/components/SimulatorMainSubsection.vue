<!-- src/components/SimulatorMainSubsection.vue -->
<template>
  <div class="card">
    <div class="card-header">
      <div class="card-title">🚗 A* 알고리즘 자율 주차 시뮬레이션</div>
      <div class="legend">
        <span class="dot red"></span>주차됨
        <span class="dot green"></span>빈자리
        <span v-if="selectedCar" class="legend-current">
          선택된 차량: <strong>🚗{{ selectedCar }}</strong>
        </span>
      </div>
    </div>

    <div class="parking-grid">
      <div
        v-for="(cell, cellIndex) in flattenGridWithEntryExit(currentGrid)"
        :key="cellIndex"
        class="cell"
        :class="getCellClass(cell, cellIndex)"
        @click="handleCellClick(cellIndex, cell)"
      >
        <template v-if="cell === 'ENTRY'">
          <div class="code">ENTRY</div>
        </template>
        <template v-else-if="cell === 'EXIT'">
          <div class="code">EXIT</div>
        </template>
        <template v-else-if="cell === 'BLANK'">
        </template>
        <template v-else-if="typeof cell === 'number' && cell !== 0">
          <div class="car">{{ cell }}</div>
        </template>
        <template v-else>
          <div class="code">{{ getPositionCode(cellIndex) }}</div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useLogStore } from '@/stores/LogStore'

const currentGrid = ref([[1, 2, 3],[4, 5, 6],[0, 7, 8]])
const moveCount = ref(0)
const isLoading = ref(false)
const isAutoSolving = ref(false)
const errorMessage = ref('')
const selectedCar = ref(null)
const pathSteps = ref([])
const currentPathStep = ref(-1)
const exitedCars = ref([])
const showHeuristic = ref(false)
const heuristicValues = ref({})
const logStore = useLogStore()

const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

const flattenGrid = (grid) => grid.flat()
const indexToPosition = (index) => ({ row: Math.floor(index / 4), col: index % 4 })
const getPositionCode = (index) => {
  if (index === 0 || index === 4 || index === 8) return ''
  const gridIndex = index - Math.floor(index / 4) - 1
  const pos = { row: Math.floor(gridIndex / 3), col: gridIndex % 3 }
  const rowNames = ['A', 'B', 'C']
  return `${rowNames[pos.row]}${pos.col + 1}`
}
const findCarPosition = (grid, carNumber) => {
  for (let row = 0; row < 3; row++) for (let col = 0; col < 3; col++) if (grid[row][col] === carNumber) return { row, col }
  return null
}
const isAdjacent = (p1, p2) => (Math.abs(p1.row - p2.row) + Math.abs(p1.col - p2.col)) === 1
const calculateManhattanDistance = (p1, p2) => Math.abs(p1.row - p2.row) + Math.abs(p1.col - p2.col)

const updateHeuristicValues = () => {
  if (!showHeuristic.value) { heuristicValues.value = {}; return }
  const exitPos = { row: 2, col: 0 }
  const newValues = {}
  currentGrid.value.forEach((row, r) => row.forEach((cell, c) => {
    if (cell !== 0) { newValues[r * 3 + c] = calculateManhattanDistance({ row:r, col:c }, exitPos) }
  }))
  heuristicValues.value = newValues
}

const isExitingCar = (cellIndex, cellValue) => cellIndex === 6 && cellValue !== 0
const isCarToExit = (cellIndex, cellValue) => {
  if (currentPathStep.value < 0 || currentPathStep.value >= pathSteps.value.length) return false
  const step = pathSteps.value[currentPathStep.value]
  if (!step.to || !step.car) return false
  const isExitMove = step.to[0] === 2 && step.to[1] === 0
  return isExitMove && cellValue === step.car
}
const isMovable = (cellIndex) => {
  if (isLoading.value) return false
  if (cellIndex === 0 || cellIndex === 4 || cellIndex === 8) return false
  const actualGridIndex = getActualGridIndex(cellIndex)
  if (actualGridIndex === null) return false
  const row = Math.floor(actualGridIndex / 3), col = actualGridIndex % 3
  const cell = currentGrid.value[row][col]
  if (cell === 0) return false
  const exitPos = { row: 2, col: 0 }
  return isAdjacent({ row, col }, exitPos) && currentGrid.value[2][0] === 0
}
const getActualGridIndex = (cellIndex) => ({1:0,2:1,3:2,5:3,6:4,7:5,9:6,10:7,11:8}[cellIndex] || null)

/* 서버 액션 */
const moveCarToExit = async (carNumber, fromPosition) => {
  try {
    const response = await fetch(`${API_BASE_URL}/simulation/move_to_exit`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ grid: currentGrid.value, car_number: carNumber, from_position: fromPosition })
    })
    const data = await response.json()
    if (data.success) {
      if (fromPosition.row === 2 && fromPosition.col === 0) {
        await new Promise(r => setTimeout(r, 1000))
        currentGrid.value = data.new_grid
      } else {
        await animateCarToExit(carNumber, fromPosition, { row: 2, col: 0 })
        await new Promise(r => setTimeout(r, 1000))
        currentGrid.value = data.new_grid
      }
      moveCount.value += 1; exitedCars.value.push(carNumber); selectedCar.value = null; errorMessage.value = ''; updateHeuristicValues()
      setTimeout(() => { alert(`🎉 차량 ${carNumber}번이 성공적으로 출차했습니다!`) }, 300)
    } else { errorMessage.value = data.message || '차량을 이동할 수 없습니다.' }
  } catch (error) { console.error('API 호출 오류:', error); errorMessage.value = '서버 연결에 실패했습니다.' }
}
const animateCarToExit = async (carNumber, fromPos, toPos) => {
  await new Promise(r => setTimeout(r, 1000))
  const tempGrid = [...currentGrid.value.map(row => [...row])]
  tempGrid[fromPos.row][fromPos.col] = 0
  tempGrid[toPos.row][toPos.col] = carNumber
  currentGrid.value = tempGrid
  updateHeuristicValues()
}
const rearrangeCars = async (targetCar) => {
  try {
    isLoading.value = true
    const response = await fetch(`${API_BASE_URL}/simulation/rearrange_for_exit`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ grid: currentGrid.value, target_car: targetCar })
    })
    const data = await response.json()
    if (data.success) {
      pathSteps.value = data.movement_steps || []
      currentPathStep.value = 0
      logStore.setPlan(pathSteps.value)
      await animateRearrangement(data.movement_steps)
      errorMessage.value = ''
    } else { errorMessage.value = data.message || '차량 재배치에 실패했습니다.' }
  } catch (error) { console.error('API 호출 오류:', error); errorMessage.value = '서버 연결에 실패했습니다.' }
  finally { isLoading.value = false }
}

/* 렌더링 보조 */
const flattenGridWithEntryExit = (grid) => {
  const result = []
  result.push('ENTRY', ...grid[0])
  result.push('BLANK', ...grid[1])
  result.push('EXIT', ...grid[2])
  return result
}
const getCellClass = (cell, cellIndex) => ({
  'entry': cell === 'ENTRY',
  'exit': cell === 'EXIT',
  'blank': cell === 'BLANK',
  'exit-cell': cellIndex === 8,
  'occupied': typeof cell === 'number' && cell !== 0,
  'empty': typeof cell === 'number' && cell === 0,
  'selected': selectedCar.value === cell,
  'loading': isLoading.value
})

/* 이벤트 */
const handleCellClick = async (cellIndex, cellValue) => {
  if (cellValue === 'ENTRY' || cellValue === 'EXIT' || cellValue === 'BLANK') return
  if (cellValue === 0 || isLoading.value) return
  const actualGridIndex = getActualGridIndex(cellIndex)
  if (actualGridIndex === null) return
  const row = Math.floor(actualGridIndex / 3), col = actualGridIndex % 3
  const cellPos = { row, col }
  selectedCar.value = cellValue
  if (isMovable(cellIndex)) { await moveCarToExit(cellValue, cellPos) } else { await rearrangeCars(cellValue) }
}

/* 유틸 */
const resetParking = () => {
  const nums = Array.from({ length: 9 }, (_, i) => i)
  for (let i = nums.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [nums[i], nums[j]] = [nums[j], nums[i]] }
  currentGrid.value = [ nums.slice(0, 3), nums.slice(3, 6), nums.slice(6, 9) ]
  moveCount.value = 0; errorMessage.value = ''; selectedCar.value = null; pathSteps.value = []; currentPathStep.value = -1; exitedCars.value = []; isAutoSolving.value = false; updateHeuristicValues(); logStore.clearPlan()
}
const props = defineProps({ currentGrid: Array })
const emit = defineEmits(['reset-parking'])

const stepByStep = async () => {
  if (currentPathStep.value >= pathSteps.value.length - 1) return
  await new Promise(r => setTimeout(r, 1000))
  currentPathStep.value++
  const step = pathSteps.value[currentPathStep.value]
  logStore.setCurrentStep(currentPathStep.value)
  if (step.grid) { currentGrid.value = step.grid; moveCount.value++; updateHeuristicValues(); await new Promise(r => setTimeout(r, 1000)) }
}
const jumpToStep = async (stepIndex) => {
  if (stepIndex < 0 || stepIndex >= pathSteps.value.length) return
  await new Promise(r => setTimeout(r, 500))
  currentPathStep.value = stepIndex
  const step = pathSteps.value[stepIndex]
  logStore.setCurrentStep(stepIndex)
  if (step.grid) { currentGrid.value = step.grid; moveCount.value = stepIndex + 1; updateHeuristicValues() }
}
const animateRearrangement = async (steps) => {
  for (let i = 0; i < steps.length; i++) {
    await new Promise(r => setTimeout(r, 3000))
    const step = steps[i]
    if (step.to && step.to[0] === 2 && step.to[1] === 0) {
      const tempGrid = [...currentGrid.value.map(row => [...row])]
      tempGrid[step.from[0]][step.from[1]] = 0
      tempGrid[step.to[0]][step.to[1]] = step.car
      currentGrid.value = tempGrid
      await new Promise(r => setTimeout(r, 1000))
      const finalGrid = [...currentGrid.value.map(row => [...row])]
      finalGrid[step.to[0]][step.to[1]] = 0
      currentGrid.value = finalGrid
      exitedCars.value.push(step.car)
      await new Promise(r => setTimeout(r, 1000))
    } else {
      currentGrid.value = step.grid
      await new Promise(r => setTimeout(r, 1000))
    }
    moveCount.value++; currentPathStep.value = i; logStore.setCurrentStep(i); updateHeuristicValues()
  }
}

/* 감시자 */
watch(showHeuristic, updateHeuristicValues)
watch(currentGrid, updateHeuristicValues, { deep: true })
watch(pathSteps, (v) => { logStore.setPlan(v) }, { deep: true })
watch(currentPathStep, (v) => { if (v >= -1) logStore.setCurrentStep(v) })

onMounted(() => { resetParking() })
defineExpose({ resetParking })
</script>

<style scoped>
.card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px; box-shadow: var(--shadow-sm); }
.card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; gap: 16px; flex-wrap: wrap; }
.card-title { font-weight: 700; margin-bottom: 0; font-size: 16px; color: var(--text); }

/* 범례 */
.legend { display: flex; align-items: center; gap: 16px; color: var(--muted); font-size: 12px; margin-bottom: 0; flex-wrap: wrap; }
.dot { width:10px; height:10px; border-radius:50%; display:inline-block; margin-right:2px; }
.dot.red { background: var(--danger); }
.dot.green { background: var(--success); }
.legend-current { margin-left: 8px; color: var(--text); }
.legend-current strong { margin-left: 4px; color: #FF5722; }

/* 그리드 */
.parking-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  max-width: 780px;
  margin: 8px auto 0;
}

.cell {
  border-radius: 14px;
  border: 1px solid var(--border);
  padding: 10px;
  aspect-ratio: 2.8 / 1;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  user-select: none; transition: transform .1s ease, box-shadow .2s ease;
  cursor: pointer; position: relative; box-shadow: var(--shadow-xs);
}
.cell:hover { transform: translateY(-1px); box-shadow: var(--shadow-sm); }

.cell.empty { background: var(--success); color: #fff; }
.cell.occupied { background: var(--danger); color: #fff; }
.cell.selected { background: linear-gradient(135deg, #fd79a8, #fdcb6e) !important; color: white; }

.cell.entry, .cell.exit { background: #97a09d; color: #fff; }
.cell.blank { background: transparent; border-color: transparent; pointer-events: none; }

/* 텍스트 */
.code { font-weight: 800; font-size: 18px; letter-spacing: 0.3px; }
.car { font-weight: 800; font-size: 16px; }

/* 진행/로그 바 재사용 (시뮬레이터 Aside와 동일) */
.path-controls{ margin-bottom:12px; }
.path-progress{ display:flex; align-items:center; gap:12px; margin-bottom:12px; }
.progress-bar{ flex:1; height:6px; background:var(--border); border-radius:3px; overflow:hidden; }
.progress-fill{ height:100%; background:var(--brand); transition: width .3s ease; }
.progress-text{ font-weight:700; color:var(--brand); font-size:13px; }

.logs { list-style:none; padding:0; margin:0; display:grid; gap:6px; font-size:13px; max-height:300px; overflow-y:auto; }
.logs li { display:flex; gap:8px; padding:8px 10px; border-radius: 10px; cursor:pointer; transition: all .2s ease; align-items:flex-start; border:1px solid var(--border); }
.log-future{ background: var(--surface-2); color:#6c757d; }
.log-current{ background:#e7f5ff; color: var(--brand); border-color:#d0ebff; }
.log-completed{ background:#ebfbee; color: var(--success); border-color:#c3fae8; }
.log-number{ font-weight:700; font-size:11px; background: rgba(255,255,255,.8); color:#495057; padding:2px 6px; border-radius:10px; min-width:20px; text-align:center; flex-shrink:0; }
.log-content{ flex:1; line-height:1.3; }

/* 반응형 */
@media (max-width: 980px) { .parking-grid { grid-template-columns: 1fr; } }
@media (max-width: 560px) { .parking-grid { gap: 8px; } .cell { padding: 8px; } }

/* 높이 조절 */
.cell { aspect-ratio: 3.2 / 1; }
@media (max-width: 1120px) { .cell { aspect-ratio: 3.0 / 1; } }
@media (max-width: 980px)  { .cell { aspect-ratio: 2.8 / 1; } }
</style>
