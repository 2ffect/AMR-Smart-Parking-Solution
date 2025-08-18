<!-- src/components/Frame.vue -->
<template>
  <div class="app-container">
    <header class="app-header">
      <h1>이공칠모빌리티 오토파커 관리 시스템</h1>
      <div class="mode-toggle">
        <button 
          @click="toggleMode" 
          :class="['toggle-btn', { 'simulator-mode': isSimulatorMode }]"
        >
          <span class="toggle-icon">{{ isSimulatorMode ? '🤖' : '🚗' }}</span>
          {{ isSimulatorMode ? '시뮬레이터 모드' : '일반 관리 모드' }}
        </button>
      </div>
    </header>

    <div class="layout">
      <template v-if="isSimulatorMode">
        <SimulatorAsideSubsection 
          :is-loading="isLoading"
          :move-count="moveCount"
          :path-steps="pathSteps"
          :current-path-step="currentPathStep"
          :exited-cars-count="exitedCars.length"
          :error-message="errorMessage"
          @reset="resetParking"
          @step-by-step="stepByStep"
          @jump-to-step="jumpToStep"
        />
        <SimulatorMainSubsection 
          ref="simMain"
          :current-grid="currentGrid"
          :selected-car="selectedCar"
          :show-coordinates="showCoordinates"
          :heuristic-values="heuristicValues"
          :is-loading="isLoading"
          :current-path-step="currentPathStep"
          :path-steps="pathSteps"
          @cell-click="handleCellClick"
        />
      </template>
      
      <template v-else>
        <AsideSubsection />
        <MainSubsection />
      </template>
    </div>
  </div>
</template>

<script>
import AsideSubsection from './AsideSubsection.vue';
import MainSubsection from './MainSubsection.vue';
import SimulatorAsideSubsection from './SimulatorAsideSubsection.vue';
import SimulatorMainSubsection from './SimulatorMainSubsection.vue';
import { useLogStore } from '@/stores/LogStore';

export default {
  name: 'Frame',
  components: {
    AsideSubsection,
    MainSubsection,
    SimulatorAsideSubsection,
    SimulatorMainSubsection,
  },
  data() {
    return {
      isSimulatorMode: false,
      currentGrid: [[1,2,3], [4,5,6], [0,7,8]],
      moveCount: 0,
      isLoading: false,
      errorMessage: '',
      selectedCar: null,
      pathSteps: [],
      currentPathStep: -1,
      exitedCars: [],
      showCoordinates: false,
      heuristicValues: {}
    }
  },
  methods: {
    toggleMode() { this.isSimulatorMode = !this.isSimulatorMode },
    resetParking() {
      const store = useLogStore()
      const nums = Array.from({ length: 9 }, (_, i) => i)
      for (let i = nums.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1))
        ;[nums[i], nums[j]] = [nums[j], nums[i]]
      }
      this.currentGrid = [ nums.slice(0, 3), nums.slice(3, 6), nums.slice(6, 9) ]
      this.moveCount = 0
      this.errorMessage = ''
      this.selectedCar = null
      this.pathSteps = []
      this.currentPathStep = -1
      this.exitedCars = []
      this.showCoordinates = false
      this.heuristicValues = {}
      try { this.$refs.simMain && this.$refs.simMain.resetParking() } catch (e) {}
      store.clearPlan()
    },
    stepByStep() {},
    jumpToStep(index) {},
    handleCellClick(cellIndex, cellValue) {}
  }
}
</script>

<style scoped>
/* ===== 공통 토큰 (전역 적용) ===== */
:global(:root){
  --brand:#1c7ed6;           /* 주요 포인트/링크/프로그레스 */
  --success:#38d9a9;         /* 빈자리 */
  --danger:#fa5252;          /* 점유 */
  --purple:#8e44ad;          /* 로봇 */
  --surface:#ffffff;         /* 카드 배경 */
  --surface-2:#f8f9fa;       /* 박스/보조 배경 */
  --border:#e9ecef;
  --text:#212529;
  --muted:#868e96;

  --radius:16px;
  --shadow-xs: 0 2px 6px rgba(2,6,23,.06);
  --shadow-sm: 0 4px 14px rgba(2,6,23,.08);
  --shadow-md: 0 10px 24px rgba(2,6,23,.12);
}

/* 글로벌 타이포 살짝 개선 */
:global(html){ font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Inter", "Noto Sans KR", "Apple SD Gothic Neo", "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }

/* 컨테이너 */
.app-container {
  max-width: 1200px;
  margin: 24px auto;
  padding: 0 16px;
}

/* 헤더 */
.app-header { margin-bottom: 16px; display: flex; flex-direction: column; gap: 12px; }
.app-header h1 {
  font-size: 20px; font-weight: 800; letter-spacing: -.2px; color: var(--text);
}

/* 레이아웃 */
.layout {
  display: grid;
  grid-template-columns: 280px 1fr; 
  gap: 20px;
}

/* 모드 토글 버튼 */
.mode-toggle { display: flex; justify-content: flex-end; }
.toggle-btn {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 10px 14px;
  cursor: pointer;
  transition: all 0.2s ease;
  color: var(--text);
  display: inline-flex; align-items: center; gap: 8px;
  box-shadow: var(--shadow-xs);
}
.toggle-btn:hover { transform: translateY(-1px); box-shadow: var(--shadow-sm); }
.toggle-btn.simulator-mode{
  background: #e8f0ff;
  border-color: #cfe1ff;
  color: var(--brand);
}
.toggle-icon { margin-right: 4px; }

@media (max-width: 980px) {
  .layout { grid-template-columns: 1fr; }
}
</style>
