<template>
  <!-- 주차장 섹션 -->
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
        :data-cell-index="cellIndex"
        class="cell"
        :class="getCellClass(cell, cellIndex)"
        @click="handleCellClick(cellIndex, cell)"
      >
      <div class="cell-content" :class="getCellContentClass(cellIndex)">
        <template v-if="cell === 'ENTRY'">
          <div class="code">ENTRY</div>
        </template>
        <template v-else-if="cell === 'EXIT'">
          <div class="code">EXIT</div>
        </template>
        <template v-else-if="cell === 'BLANK'">
          <!-- 빈 공간 -->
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
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useLogStore } from '@/stores/LogStore'

// 상태 관리
const currentGrid = ref([
  [1, 2, 3],
  [4, 5, 6],
  [0, 7, 8]
])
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
const animatingCells = ref(new Set())
const movingCar = ref(null)
const moveDirection = ref({})
const EXIT_CELL_INDEX = 8
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

// 유틸리티 함수들
const flattenGrid = (grid) => grid.flat()

const indexToPosition = (index) => ({
  row: Math.floor(index / 4),
  col: index % 4
})


// // 셀 콘텐츠 클래스 계산
// const getCellContentClass = (cellIndex) => {
//   return {
//     'slide-out': animatingCells.value.has(cellIndex) && moveDirection.value[cellIndex] === 'out',
//     'slide-in': animatingCells.value.has(cellIndex) && moveDirection.value[cellIndex] === 'in'
//   }
// }

// getCellContentClass 함수 개선
const getCellContentClass = (cellIndex) => {
  return {
    'slide-out': animatingCells.value.has(cellIndex) && moveDirection.value[cellIndex] === 'out',
    'slide-in': animatingCells.value.has(cellIndex) && moveDirection.value[cellIndex] === 'in',
    'slide-exit-out': animatingCells.value.has(cellIndex) && moveDirection.value[cellIndex] === 'exit-out'
  }
}

// 이동 애니메이션 함수
const animateCarMove = async (fromIndex, toIndex, carNumber) => {
  // 이동 시작 표시
  animatingCells.value.add(fromIndex)
  animatingCells.value.add(toIndex)
  moveDirection.value[fromIndex] = 'out'
  moveDirection.value[toIndex] = 'in'
  movingCar.value = carNumber
  
  // 애니메이션 대기
  await new Promise(resolve => setTimeout(resolve, 800))
  
  // 정리
  animatingCells.value.delete(fromIndex)
  animatingCells.value.delete(toIndex)
  delete moveDirection.value[fromIndex]
  delete moveDirection.value[toIndex]
  movingCar.value = null
}
// 기존 상태 변수들 아래에 추가

const getPositionCode = (index) => {
  // ENTRY, EXIT, BLANK 위치는 제외
  if (index === 0 || index === 4 || index === 8) return ''

  // 실제 그리드 위치 계산
  const gridIndex = index - Math.floor(index / 4) - 1
  const pos = {
    row: Math.floor(gridIndex / 3),
    col: gridIndex % 3
  }
  const rowNames = ['A', 'B', 'C']
  return `${rowNames[pos.row]}${pos.col + 1}`
}

const findCarPosition = (grid, carNumber) => {
  for (let row = 0; row < 3; row++) {
    for (let col = 0; col < 3; col++) {
      if (grid[row][col] === carNumber) {
        return { row, col }
      }
    }
  }
  return null
}

const isAdjacent = (pos1, pos2) => {
  const rowDiff = Math.abs(pos1.row - pos2.row)
  const colDiff = Math.abs(pos1.col - pos2.col)
  return (rowDiff === 1 && colDiff === 0) || (rowDiff === 0 && colDiff === 1)
}

// 맨해튼 거리 계산
const calculateManhattanDistance = (pos1, pos2) => {
  return Math.abs(pos1.row - pos2.row) + Math.abs(pos1.col - pos2.col)
}

// 휴리스틱 값 계산 및 업데이트
const updateHeuristicValues = () => {
  if (!showHeuristic.value) {
    heuristicValues.value = {}
    return
  }

  const exitPos = { row: 2, col: 0 }
  const newValues = {}

  currentGrid.value.forEach((row, rowIndex) => {
    row.forEach((cell, colIndex) => {
      if (cell !== 0) {
        const cellIndex = rowIndex * 3 + colIndex
        const cellPos = { row: rowIndex, col: colIndex }
        newValues[cellIndex] = calculateManhattanDistance(cellPos, exitPos)
      }
    })
  })

  heuristicValues.value = newValues
}

// 경로 하이라이트 관련
const isExitingCar = (cellIndex, cellValue) => {
  return cellIndex === 6 && cellValue !== 0
}

const isCarToExit = (cellIndex, cellValue) => {
  if (currentPathStep.value < 0 || currentPathStep.value >= pathSteps.value.length) return false

  const step = pathSteps.value[currentPathStep.value]
  if (!step.to || !step.car) return false

  const isExitMove = step.to[0] === 2 && step.to[1] === 0
  return isExitMove && cellValue === step.car
}

const isMovable = (cellIndex) => {
  if (isLoading.value) return false

  // ENTRY, EXIT, BLANK은 이동 불가
  if (cellIndex === 0 || cellIndex === 4 || cellIndex === 8) return false

  // 실제 그리드에서의 위치 계산
  const actualGridIndex = getActualGridIndex(cellIndex)
  if (actualGridIndex === null) return false

  const row = Math.floor(actualGridIndex / 3)
  const col = actualGridIndex % 3
  const cell = currentGrid.value[row][col]

  if (cell === 0) return false

  const cellPos = { row, col }
  const exitPos = { row: 2, col: 0 }
  return isAdjacent(cellPos, exitPos) && currentGrid.value[2][0] === 0
}

const getActualGridIndex = (cellIndex) => {
  // 4x3 그리드에서 실제 3x3 그리드 인덱스로 변환
  const mapping = {
    1: 0, 2: 1, 3: 2,    // ENTRY + 첫째줄
    5: 3, 6: 4, 7: 5,    // BLANK + 둘째줄
    9: 6, 10: 7, 11: 8   // EXIT + 셋째줄
  }
  return mapping[cellIndex] || null
}

// // API 호출 함수들
// const moveCarToExit = async (carNumber, fromPosition) => {
//   try {
//     const response = await fetch(`/simulation/move_to_exit`, {
//       method: 'POST',
//       headers: { 'Content-Type': 'application/json' },
//       body: JSON.stringify({
//         grid: currentGrid.value,
//         car_number: carNumber,
//         from_position: fromPosition
//       })
//     })

//     const data = await response.json()

//     if (data.success) {
//       if (fromPosition.row === 2 && fromPosition.col === 0) {
//         await new Promise(resolve => setTimeout(resolve, 1000))
//         currentGrid.value = data.new_grid
//       } else {
//         await animateCarToExit(carNumber, fromPosition, { row: 2, col: 0 })
//         await new Promise(resolve => setTimeout(resolve, 1000))
//         currentGrid.value = data.new_grid
//       }

//       moveCount.value += 1
//       exitedCars.value.push(carNumber)
//       selectedCar.value = null
//       errorMessage.value = ''
//       updateHeuristicValues()

//       setTimeout(() => {
//         alert(`🎉 차량 ${carNumber}번이 성공적으로 출차했습니다!`)
//       }, 300)
//     } else {
//       errorMessage.value = data.message || '차량을 이동할 수 없습니다.'
//     }
//   } catch (error) {
//     console.error('API 호출 오류:', error)
//     errorMessage.value = '서버 연결에 실패했습니다.'
//   }
// }
// `${API_BASE_URL}/robot/position`
// moveCarToExit 함수에서 Alert 타이밍 개선
const moveCarToExit = async (carNumber, fromPosition) => {
  try {
    const response = await fetch(`${API_BASE_URL}/simulation/move_to_exit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        grid: currentGrid.value,
        car_number: carNumber,
        from_position: fromPosition
      })
    })

    const data = await response.json()

    if (data.success) {
      if (fromPosition.row === 2 && fromPosition.col === 0) {
        // 이미 C1에 있는 경우
        await showExitSequence(carNumber)
        currentGrid.value = data.new_grid
      } else {
        // 다른 위치에서 EXIT로 이동
        await animateCarToExit(carNumber, fromPosition, { row: 2, col: 0 })
        currentGrid.value = data.new_grid
      }

      // 상태 업데이트
      moveCount.value += 1
      exitedCars.value.push(carNumber)
      selectedCar.value = null
      errorMessage.value = ''
      updateHeuristicValues()

      // 🎯 일관된 Alert - 모든 애니메이션 완료 후
      showExitNotification(carNumber)
      
    } else {
      errorMessage.value = data.message || '차량을 이동할 수 없습니다.'
    }
  } catch (error) {
    console.error('API 호출 오류:', error)
    errorMessage.value = '서버 연결에 실패했습니다.'
  }
}

// 개선된 알림 시스템
const showExitNotification = (carNumber) => {
  // Alert 대신 더 부드러운 토스트 알림
  const notification = document.createElement('div')
  notification.className = 'exit-notification'
  notification.innerHTML = `
    <div class="notification-content">
      <span class="notification-icon">🎉</span>
      <span class="notification-text">차량 ${carNumber}번이 성공적으로 출차했습니다!</span>
    </div>
  `
  
  document.body.appendChild(notification)
  
  // 3초 후 제거
  setTimeout(() => {
    notification.classList.add('fade-out')
    setTimeout(() => {
      if (notification.parentNode) {
        notification.parentNode.removeChild(notification)
      }
    }, 300)
  }, 3000)
}

// // animateCarToExit 함수 개선
// const animateCarToExit = async (carNumber, fromPos, toPos) => {
//   const fromIndex = getGridIndexFromPosition(fromPos)
//   const toIndex = getGridIndexFromPosition(toPos)
  
//   // 출차 전 잠시 대기 (준비 동작)
//   await new Promise(resolve => setTimeout(resolve, 500))
  
//   // 슬라이드 애니메이션 실행
//   await animateCarMove(fromIndex, toIndex, carNumber)
  
//   // 실제 데이터 업데이트
//   const tempGrid = [...currentGrid.value.map(row => [...row])]
//   tempGrid[fromPos.row][fromPos.col] = 0
//   tempGrid[toPos.row][toPos.col] = carNumber
//   currentGrid.value = tempGrid
//   updateHeuristicValues()
  
//   // 출차 완료 후 추가 효과
//   await new Promise(resolve => setTimeout(resolve, 300))
// }

// animateCarToExit 함수 완전 개선
const animateCarToExit = async (carNumber, fromPos, toPos) => {
  const fromIndex = getGridIndexFromPosition(fromPos)
  const exitIndex = EXIT_CELL_INDEX // EXIT 셀로 직접 이동
  
  // 1. 출차 준비 애니메이션
  await new Promise(resolve => setTimeout(resolve, 300))
  
  // 2. EXIT으로 직접 이동 애니메이션
  await animateCarMoveToExit(fromIndex, exitIndex, carNumber)
  
  // 3. 원본 위치 정리
  const tempGrid = [...currentGrid.value.map(row => [...row])]
  tempGrid[fromPos.row][fromPos.col] = 0
  currentGrid.value = tempGrid
  updateHeuristicValues()
  
  // 4. EXIT에서 차량 표시 및 퇴장 애니메이션
  await showExitSequence(carNumber)
}

// EXIT 전용 애니메이션 함수
const animateCarMoveToExit = async (fromIndex, exitIndex, carNumber) => {
  // 시작 표시
  animatingCells.value.add(fromIndex)
  moveDirection.value[fromIndex] = 'exit-out'
  movingCar.value = carNumber
  
  // EXIT 셀에 특별한 처리
  const exitCell = document.querySelector(`[data-cell-index="${exitIndex}"]`)
  if (exitCell) {
    exitCell.classList.add('receiving-car')
  }
  
  // 메인 애니메이션 (EXIT 방향으로)
  await new Promise(resolve => setTimeout(resolve, 1000))
  
  // 정리
  animatingCells.value.delete(fromIndex)
  delete moveDirection.value[fromIndex]
  movingCar.value = null
  
  if (exitCell) {
    exitCell.classList.remove('receiving-car')
  }
}

// EXIT 시퀀스 표시
const showExitSequence = async (carNumber) => {
  const exitCell = document.querySelector('.cell.exit')
  if (!exitCell) return
  
  // 원본 내용 백업
  const originalContent = exitCell.innerHTML
  
  // EXIT에 차량 표시
  exitCell.innerHTML = `
    <div class="cell-content exiting-sequence">
      <div class="car-exiting">🚗${carNumber}</div>
      <div class="exit-text">EXITING</div>
    </div>
  `
  exitCell.classList.add('car-at-exit')
  
  // 1.5초 동안 EXIT에 머물기
  await new Promise(resolve => setTimeout(resolve, 1500))
  
  // 퇴장 애니메이션
  exitCell.classList.add('car-leaving')
  await new Promise(resolve => setTimeout(resolve, 800))
  
  // 원래 상태로 복원
  exitCell.innerHTML = originalContent
  exitCell.classList.remove('car-at-exit', 'car-leaving')
}

const getGridIndexFromPosition = (pos) => {
  return pos.row * 3 + pos.col
}

const rearrangeCars = async (targetCar) => {
  try {
    isLoading.value = true
    const response = await fetch(`${API_BASE_URL}/simulation/rearrange_for_exit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        grid: currentGrid.value,
        target_car: targetCar
      })
    })

    const data = await response.json()

    if (data.success) {
      pathSteps.value = data.movement_steps || []
      currentPathStep.value = 0
      logStore.setPlan(pathSteps.value)
      await animateRearrangement(data.movement_steps)
      errorMessage.value = ''
    } else {
      errorMessage.value = data.message || '차량 재배치에 실패했습니다.'
    }
  } catch (error) {
    console.error('API 호출 오류:', error)
    errorMessage.value = '서버 연결에 실패했습니다.'
  } finally {
    isLoading.value = false
  }
}

// script에 이 함수들을 추가
const flattenGridWithEntryExit = (grid) => {
  const result = []

  // 첫 번째 행: ENTRY + 첫 번째 행
  result.push('ENTRY', ...grid[0])

  // 두 번째 행: BLANK + 두 번째 행
  result.push('BLANK', ...grid[1])

  // 세 번째 행: EXIT + 세 번째 행
  result.push('EXIT', ...grid[2])

  return result
}

const getCellClass = (cell, cellIndex) => {
  return {
    'entry': cell === 'ENTRY',
    'exit': cell === 'EXIT',
    'blank': cell === 'BLANK',
    'exit-cell': cellIndex === 8,
    'occupied': typeof cell === 'number' && cell !== 0,
    'empty': typeof cell === 'number' && cell === 0,
    'selected': selectedCar.value === cell,
    'loading': isLoading.value,
    'moving': animatingCells.value.has(cellIndex), // 새로 추가
    'cell-highlight': movingCar.value === cell && typeof cell === 'number' // 새로 추가
  }
}

// 이벤트 핸들러들
// handleCellClick 함수에서 차량 8 특별 처리
const handleCellClick = async (cellIndex, cellValue) => {
  if (cellValue === 'ENTRY' || cellValue === 'EXIT' || cellValue === 'BLANK') return
  if (cellValue === 0 || isLoading.value) return

  const actualGridIndex = getActualGridIndex(cellIndex)
  if (actualGridIndex === null) return

  const row = Math.floor(actualGridIndex / 3)
  const col = actualGridIndex % 3
  const cellPos = { row, col }

  selectedCar.value = cellValue

  // 차량 8의 경우 특별한 애니메이션 효과 추가
  if (cellValue === 8) {
    // 선택 효과를 더 강조
    await new Promise(resolve => setTimeout(resolve, 300))
  }

  if (isMovable(cellIndex)) {
    await moveCarToExit(cellValue, cellPos)
  } else {
    await rearrangeCars(cellValue)
  }
}

const resetParking = () => {
  const nums = Array.from({ length: 9 }, (_, i) => i)
  for (let i = nums.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[nums[i], nums[j]] = [nums[j], nums[i]]
  }

  currentGrid.value = [
    nums.slice(0, 3),
    nums.slice(3, 6),
    nums.slice(6, 9),
  ]

  moveCount.value = 0
  errorMessage.value = ''
  selectedCar.value = null
  pathSteps.value = []
  currentPathStep.value = -1
  exitedCars.value = []
  isAutoSolving.value = false
  updateHeuristicValues()
  logStore.clearPlan()
}

const props = defineProps({
  currentGrid: Array,
  // ...
})

const emit = defineEmits(['reset-parking'])

const stepByStep = async () => {
  if (currentPathStep.value >= pathSteps.value.length - 1) return

  await new Promise(resolve => setTimeout(resolve, 1000))

  currentPathStep.value++
  const step = pathSteps.value[currentPathStep.value]
  logStore.setCurrentStep(currentPathStep.value)

  if (step.grid) {
    currentGrid.value = step.grid
    moveCount.value++
    updateHeuristicValues()

    await new Promise(resolve => setTimeout(resolve, 1000))
  }
}

const jumpToStep = async (stepIndex) => {
  if (stepIndex < 0 || stepIndex >= pathSteps.value.length) return

  await new Promise(resolve => setTimeout(resolve, 500))

  currentPathStep.value = stepIndex
  const step = pathSteps.value[stepIndex]
  logStore.setCurrentStep(stepIndex)

  if (step.grid) {
    currentGrid.value = step.grid
    moveCount.value = stepIndex + 1
    updateHeuristicValues()
  }
}

const animateRearrangement = async (steps) => {
  for (let i = 0; i < steps.length; i++) {
    await new Promise(resolve => setTimeout(resolve, 3000))

    const step = steps[i]

    if (step.to && step.to[0] === 2 && step.to[1] === 0) {
      const tempGrid = [...currentGrid.value.map(row => [...row])]
      tempGrid[step.from[0]][step.from[1]] = 0
      tempGrid[step.to[0]][step.to[1]] = step.car
      currentGrid.value = tempGrid

      await new Promise(resolve => setTimeout(resolve, 1000))

      const finalGrid = [...currentGrid.value.map(row => [...row])]
      finalGrid[step.to[0]][step.to[1]] = 0
      currentGrid.value = finalGrid

      exitedCars.value.push(step.car)

      await new Promise(resolve => setTimeout(resolve, 1000))
    } else {
      currentGrid.value = step.grid
      await new Promise(resolve => setTimeout(resolve, 1000))
    }

    moveCount.value++
    currentPathStep.value = i
    logStore.setCurrentStep(i)
    updateHeuristicValues()
  }
}

// 감시자
watch(showHeuristic, updateHeuristicValues)
watch(currentGrid, updateHeuristicValues, { deep: true })
watch(pathSteps, (v) => { logStore.setPlan(v) }, { deep: true })
watch(currentPathStep, (v) => { if (v >= -1) logStore.setCurrentStep(v) })

// 컴포넌트 마운트
onMounted(() => {
  resetParking()
})

// 외부에서 호출 가능한 메서드 노출
defineExpose({
  resetParking,
})
</script>


<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  gap: 16px;
  flex-wrap: wrap;
}

.main { display: flex; flex-direction: column; gap: 14px; }

.parking-container { background: #fff; border: 1px solid #e9ecef; border-radius: 12px; padding: 14px; }

/* ===== 카드 기본 스타일 ===== */
.card { background: #fff; border: 1px solid #e9ecef; border-radius: 12px; padding: 14px; }

.card-title {
  font-weight: 700;
  margin-bottom: 12px;
  font-size: 15px;
  color: #333;
}

/* ===== 컨트롤 버튼 ===== */
.controls {
  margin-bottom: 12px;
}

.control-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  padding: 12px 14px;
  background: #e7f5ff;
  border: 1px solid #d0ebff;
  min-height: 36px;
  font-size: 13px;
  font-weight: 600;
  color: #1c7ed6;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-right: 8px;
}

.control-btn:hover:not(:disabled) {
  background: #d0ebff;
  transform: translateY(-1px);
}

.control-btn:disabled {
  background: #f8f9fa;
  color: #adb5bd;
  border-color: #f1f3f5;
  cursor: not-allowed;
  transform: none;
}

.control-btn--step {
  background: #ebfbee;
  color: #099268;
  border-color: #c3fae8;
}

.control-btn--step:hover:not(:disabled) {
  background: #c3fae8;
  transform: translateY(-1px);
}
/* ===== 통계 그리드 ===== */
.stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.stat {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-radius: 12px;
  padding: 12px 14px;
  background: #f8f9fa;
  border: 1px solid #f1f3f5;
  min-height: 36px;
}

.stat .label {
  font-size: 13px;
  color: #495057;
}

.stat .value {
  font-size: 15px;
  letter-spacing: 0.2px;
}

/* 항목별 포인트 컬러 */
.stat--moves {
  background: #e7f5ff;
  border-color: #d0ebff;
}
.stat--moves .label, .stat--moves .value {
  color: #1c7ed6;
}

.stat--steps {
  background: #fff5f5;
  border-color: #ffc9c9;
}
.stat--steps .label, .stat--steps .value {
  color: #e03131;
}

.stat--current {
  background: #ebfbee;
  border-color: #c3fae8;
}
.stat--current .label, .stat--current .value {
  color: #099268;
}

.stat--exited {
  background: #f8f0ff;
  border-color: #e5dbff;
}
.stat--exited .label, .stat--exited .value {
  color: #5f3dc4;
}

/* ===== 범례 ===== */
.legend {
  display: flex;
  align-items: center;
  gap: 16px;
  color: #868e96;
  font-size: 12px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.dot { width:10px; height:10px; border-radius:50%; display:inline-block; margin-right:2px; }

.dot.red { background: #fa5252; }
.dot.green { background: #38d9a9; }
/* .dot.exit-dot { background: #FF416C; } */

.legend-current {
  margin-left: 8px;
  color: #495057;
}

.legend-current strong {
  margin-left: 4px;
  color: #FF5722;
}

/* ===== 주차장 레이아웃 ===== */
.parking-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr); /* 4열로 변경 */
  gap: 12px;
  max-width: 780px;
  margin: 8px auto 0;
}

.cell.entry {
  background: #97a09d;
  color: #fff;
}

/* .cell.exit {
  background: #97a09d;
  color: #fff;
} */

/* EXIT 관련 애니메이션 */
.cell.exit {
  background: #97a09d;
  color: #fff;
  transition: all 0.4s ease;
  position: relative;
  overflow: hidden;
}

/* EXIT으로 차량이 들어올 때 */
.cell.exit.receiving-car {
  background: linear-gradient(135deg, #97a09d, #74c0fc);
  animation: receivingPulse 1s ease-in-out;
}

/* EXIT에 차량이 도착했을 때 */
.cell.exit.car-at-exit {
  background: linear-gradient(135deg, #ff8cc8, #ffd43b);
  color: white;
  animation: exitingGlow 1.5s ease-in-out;
}

/* 차량이 EXIT에서 나갈 때 */
.cell.exit.car-leaving .exiting-sequence {
  animation: carDeparture 0.8s ease-in forwards;
}

/* 차량이 EXIT으로 이동할 때의 슬라이드 */
.cell-content.slide-exit-out {
  animation: slideToExit 1s cubic-bezier(0.25, 0.46, 0.45, 0.94) forwards;
}

/* 애니메이션 키프레임들 */
@keyframes receivingPulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(116, 192, 252, 0.7);
  }
  50% {
    box-shadow: 0 0 0 8px rgba(116, 192, 252, 0.3);
  }
}

@keyframes exitingGlow {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(255, 140, 200, 0.8);
  }
  50% {
    box-shadow: 0 0 0 12px rgba(255, 140, 200, 0.4);
  }
}

@keyframes slideToExit {
  0% {
    transform: translateX(0) scale(1);
    opacity: 1;
  }
  70% {
    transform: translateX(150px) scale(0.8);
    opacity: 0.7;
  }
  100% {
    transform: translateX(200px) scale(0.6);
    opacity: 0;
  }
}

@keyframes carDeparture {
  0% {
    transform: scale(1) translateY(0);
    opacity: 1;
  }
  50% {
    transform: scale(1.1) translateY(-10px);
    opacity: 0.8;
  }
  100% {
    transform: scale(0) translateY(-30px);
    opacity: 0;
  }
}

/* EXIT 차량 표시 스타일 */
.car-exiting {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 4px;
}

.exit-text {
  font-size: 10px;
  opacity: 0.8;
  letter-spacing: 1px;
}

.exiting-sequence {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}
.cell.blank {
  background: transparent;
  border-color: transparent;
  pointer-events: none;
}

/* Responsive: stack entry/exit and grid on narrow screens */
@media (max-width: 980px) {
  .parking-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .parking-container { padding: 14px; }
  .parking-grid { gap: 8px; }
  .cell { padding: 8px; }
}

/* height harmonization with aside at common desktop widths */
.cell { aspect-ratio: 3.6 / 1; }
@media (max-width: 1280px) { .cell { aspect-ratio: 3.2 / 1; } }
@media (max-width: 1120px) { .cell { aspect-ratio: 3.0 / 1; } }
@media (max-width: 980px)  { .cell { aspect-ratio: 2.8 / 1; } }
/* ===== 그리드 셀 ===== */
.cell {
  border-radius: 12px;
  border: 1px solid #e9ecef;
  padding: 10px;
  aspect-ratio: 2.8 / 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  user-select: none;
  transition: transform 0.1s ease;
  cursor: pointer;
  position: relative;
}

.cell:hover {
  transform: translateY(-1px);
}

.cell.empty {
  background: #38d9a9;
  color: #fff;
}

.cell.occupied {
  background: #fa5252;
  color: #fff;
}

.cell.car-to-exit {
  background: #FF6B35 !important;
  color: white !important;
  animation: exitTarget 1s infinite;
}

.cell.exiting-car {
  background: linear-gradient(135deg, #FF6B35, #F7931E) !important;
  color: white;
  animation: exitGlow 1s infinite;
}

.cell.selected {
  background: #8e44ad !important;
  color: white;
  animation: selectedPulse 2s infinite;
  position: relative;
}

@keyframes selectedPulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(253, 121, 168, 0.7);
  }
  50% {
    box-shadow: 0 0 0 8px rgba(253, 121, 168, 0.3);
  }
}

.code {
  font-weight: 700;
  font-size: 18px;
  letter-spacing: 0.3px;
}

/* .car {
  font-weight: 700;
  font-size: 16px;
  transition: all 0.3s ease;
  display: inline-block;
} */

/* 개선: 실제 차량 모양 */
.car {
  font-size: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 2px;
}

.car::before {
  content: "CAR  ";
  font-size: 18px;
}

/* 또는 차량 종류별 다른 아이콘 */
.car-1::before { content: "🚗"; }
.car-2::before { content: "🚙"; }
.car-3::before { content: "🚐"; }
.car-4::before { content: "🏎️"; }
.car-5::before { content: "🚓"; }
.car-6::before { content: "🚑"; }
.car-7::before { content: "🚒"; }
.car-8::before { content: "🚜"; }

.cell.moving .car {
  transform: scale(1.1);
}

.car-visual {
  position: relative;
  width: 40px;
  height: 20px;
  background: linear-gradient(45deg, #ff6b6b, #ff8e8e);
  border-radius: 8px 8px 4px 4px;
  margin: 0 auto;
}

.car-visual::before {
  content: '';
  position: absolute;
  top: -4px;
  left: 8px;
  right: 8px;
  height: 8px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 4px 4px 0 0;
}

.car-visual::after {
  content: '';
  position: absolute;
  bottom: -3px;
  left: 6px;
  right: 6px;
  height: 2px;
  background: #333;
  border-radius: 50%;
  box-shadow: 12px 0 0 #333;
}

.time {
  font-size: 12px;
  opacity: 0.9;
  margin-top: 2px;
}

/* ===== 경로 정보 ===== */
.path-controls {
  margin-bottom: 12px;
}

.path-progress {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.progress-bar {
  flex: 1;
  height: 6px;
  background: #f1f3f5;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #1c7ed6;
  transition: width 0.3s ease;
}

.progress-text {
  font-weight: 600;
  color: #1c7ed6;
  font-size: 13px;
}

/* ===== 로그 스타일 ===== */
.logs {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  gap: 6px;
  font-size: 13px;
  max-height: 300px;
  overflow-y: auto;
}

.logs li {
  display: flex;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
  align-items: flex-start;
}

.log-future {
  background: #f8f9fa;
  color: #6c757d;
}

.log-current {
  background: #e7f5ff;
  color: #1c7ed6;
  border: 1px solid #d0ebff;
}

.log-completed {
  background: #ebfbee;
  color: #099268;
  border: 1px solid #c3fae8;
}

.log-number {
  font-weight: 600;
  font-size: 11px;
  background: rgba(255, 255, 255, 0.8);
  color: #495057;
  padding: 2px 6px;
  border-radius: 10px;
  min-width: 20px;
  text-align: center;
  flex-shrink: 0;
}

.log-content {
  flex: 1;
  line-height: 1.3;
}

/* ===== 알고리즘 정보 ===== */
.algo-details {
  margin-bottom: 12px;
}

.algo-item {
  display: flex;
  gap: 8px;
  margin-bottom: 8px;
  align-items: flex-start;
}

.algo-label {
  font-weight: 600;
  color: #495057;
  font-size: 13px;
  min-width: 100px;
  flex-shrink: 0;
}

.algo-value {
  color: #6c757d;
  font-size: 13px;
  flex: 1;
}

.algo-controls {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #495057;
  cursor: pointer;
}

/* ===== 에러 카드 ===== */
.error-card {
  background: #fff5f5;
  border-color: #ffc9c9;
}

.error-card .card-title {
  color: #e03131;
}

.error-content {
  color: #e03131;
  font-size: 13px;
  padding: 8px 12px;
  background: #ffe0e0;
  border-radius: 6px;
  border: 1px solid #ffc9c9;
}

/* ===== 슬라이드 애니메이션 ===== */
.cell {
  position: relative;
  overflow: hidden;
  transition: all 0.3s ease;
}

.cell.moving {
  z-index: 10;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
  transform: scale(1.02);
  transition: all 0.8s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.cell-content {
  transition: all 0.8s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  position: relative;
}

.cell-content.slide-out {
  transform: translateX(100px) scale(0.9);
  opacity: 0;
}

.cell-content.slide-in {
  transform: translateX(-100px) scale(0.9);
  opacity: 0;
  animation: slideInAnimation 0.8s cubic-bezier(0.25, 0.46, 0.45, 0.94) forwards;
}

@keyframes slideInAnimation {
  0% {
    transform: translateX(-100px) scale(0.9);
    opacity: 0;
  }
  50% {
    transform: translateX(-20px) scale(1.1);
    opacity: 0.8;
  }
  100% {
    transform: translateX(0) scale(1);
    opacity: 1;
  }
}

.cell-highlight {
  background: linear-gradient(45deg, #ff6b6b, #ff8e8e) !important;
  animation: moveHighlight 1.2s ease-in-out;
  position: relative;
}

/* 토스트 알림 스타일 */
.exit-notification {
  position: fixed;
  top: 20px;
  right: 20px;
  background: linear-gradient(135deg, #51cf66, #40c057);
  color: white;
  padding: 16px 20px;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  animation: slideInNotification 0.4s ease-out;
  max-width: 300px;
}

.notification-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.notification-icon {
  font-size: 20px;
}

.notification-text {
  font-size: 14px;
  font-weight: 500;
  line-height: 1.3;
}

.exit-notification.fade-out {
  animation: fadeOutNotification 0.3s ease-in forwards;
}

@keyframes slideInNotification {
  0% {
    transform: translateX(100%);
    opacity: 0;
  }
  100% {
    transform: translateX(0);
    opacity: 1;
  }
}

@keyframes fadeOutNotification {
  0% {
    transform: translateX(0);
    opacity: 1;
  }
  100% {
    transform: translateX(100%);
    opacity: 0;
  }
}

@keyframes moveHighlight {
  0% { 
    box-shadow: 0 0 0 0 rgba(255, 107, 107, 0.7);
    transform: scale(1);
  }
  25% {
    box-shadow: 0 0 0 5px rgba(255, 107, 107, 0.5);
    transform: scale(1.02);
  }
  50% { 
    box-shadow: 0 0 0 10px rgba(255, 107, 107, 0.3);
    transform: scale(1.05);
  }
  75% {
    box-shadow: 0 0 0 5px rgba(255, 107, 107, 0.2);
    transform: scale(1.02);
  }
  100% { 
    box-shadow: 0 0 0 0 rgba(255, 107, 107, 0);
    transform: scale(1);
  }
}
</style>
