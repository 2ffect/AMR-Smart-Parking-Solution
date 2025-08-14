<!-- src/components/Frame.vue -->
<template>
  <div class="app-container">
    <header class="app-header">
      <h1>이공칠모빌리티 오토파커 관리 시스템</h1>
      <!-- 모드 전환 버튼 -->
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
      <!-- 조건부 렌더링으로 컴포넌트 전환 -->
      <template v-if="isSimulatorMode">
        <!-- 시뮬레이터 모드 -->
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
        <!-- 일반 관리 모드 -->
        <AsideSubsection />
        <MainSubsection />
      </template>
    </div>
  </div>
</template>

<!--  
    <div class="layout">
      <AsideSubsection />
      <MainSubsection /> 
      <SimulatorAsideSubsection />
      <SimulatorMainSubsection />
    </div>
  </div>
</template> -->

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

  // ✅ 이 부분들을 추가해야 함
  data() {
    return {
      isSimulatorMode: false,
      // 시뮬레이터 데이터들...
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
    toggleMode() {
      this.isSimulatorMode = !this.isSimulatorMode
    },
    
    resetParking() {
      const store = useLogStore()
      const nums = Array.from({ length: 9 }, (_, i) => i)
      for (let i = nums.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1))
        ;[nums[i], nums[j]] = [nums[j], nums[i]]
      }
      
      this.currentGrid = [
        nums.slice(0, 3),
        nums.slice(3, 6),
        nums.slice(6, 9),
      ]
      
      this.moveCount = 0
      this.errorMessage = ''
      this.selectedCar = null
      this.pathSteps = []
      this.currentPathStep = -1
      this.exitedCars = []
      this.showCoordinates = false
      this.heuristicValues = {}

      // 자식 시뮬레이터 내부 상태 및 로그 스토어 초기화
      try { this.$refs.simMain && this.$refs.simMain.resetParking() } catch (e) {}
      store.clearPlan()
    },

    stepByStep() {
      // 단계별 실행 로직
    },
    jumpToStep(index) {
      // 단계 점프 로직
    },
    handleCellClick(cellIndex, cellValue) {
      // 셀 클릭 로직
    }
  }
}


</script>

<style scoped>
.app-container {
  max-width: 1200px;  /* ✅ 가운데로 모으기 */
  margin: 24px auto;
  padding: 0 16px;
}

.app-header {
  margin-bottom: 16px;
}
.app-header h1 {
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -.2px;
}

.layout {
  display: grid;
  grid-template-columns: 280px 1fr; 
  gap: 20px;
}

.mode-toggle {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 16px;
}

.toggle-btn {
  background: #f0f0f0;
  border: 1px solid #ccc;
  border-radius: 4px;
  padding: 8px 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.toggle-btn:hover {
  background: #e0e0e0;
}

.toggle-icon {
  margin-right: 8px;
}

@media (max-width: 980px) {
  .layout {
    grid-template-columns: 1fr;
  }
}
</style>
