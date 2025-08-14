<!-- SimulatorAsideSubsection.vue -->
<template>
  <aside class="aside">
    <div class="card">
      <div class="card-title">🅹 주차 알고리즘 관리</div>
      <div class="controls">
        <button @click="$emit('reset')" :disabled="isLoading" class="control-btn">
          🔄 주차장 초기화
        </button>
      </div>

      <div class="stats">
        <div class="stat stat--moves">
          <span class="label">이동 횟수</span>
          <strong class="value">{{ moveCount }}</strong>
        </div>
        <div class="stat stat--steps">
          <span class="label">전체 단계</span>
          <strong class="value">{{ planTotal }}</strong>
        </div>
        <div class="stat stat--current">
          <span class="label">현재 단계</span>
          <strong class="value">{{ planCurrentDisplay }}</strong>
        </div>
        <div class="stat stat--exited">
          <span class="label">출차 완료</span>
          <strong class="value">{{ exitedCarsCount }}대</strong>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-title">📋 실행 계획</div>
      <div class="path-controls">
        <button
          @click="$emit('step-by-step')"
          :disabled="isLoading || planTotal === 0 || planCurrent >= planTotal - 1"
          class="control-btn control-btn--step"
        >
          ⏭️ 단계별 실행
        </button>
      </div>

      <div v-if="planTotal > 0" class="path-info">
        <div class="path-progress">
          <div class="progress-bar">
            <div
              class="progress-fill"
              :style="{ width: `${(planCurrent + 1) / planTotal * 100}%` }"
            ></div>
          </div>
          <span class="progress-text">
            {{ planCurrent + 1 }} / {{ planTotal }}
          </span>
        </div>

        <ul class="logs">
          <li
            v-for="(step, index) in planSteps"
            :key="index"
            :class="{
              'log-current': index === planCurrent,
              'log-completed': index < planCurrent,
              'log-future': index > planCurrent
            }"
            @click="$emit('jump-to-step', index)"
          >
            <span class="log-number">{{ index + 1 }}</span>
            <span class="log-content">
              {{ step.description }}
              <template v-if="step.car">
                - 차량 {{ step.car }}번:
                ({{ step.from[0] }},{{ step.from[1] }}) →
                ({{ step.to[0] }},{{ step.to[1] }})
              </template>
            </span>
          </li>
        </ul>
      </div>
      <div v-else class="no-path">
        차량을 클릭하거나 "최적 경로 탐색"을 실행하세요
      </div>
    </div>

    <div v-if="errorMessage" class="card error-card">
      <div class="card-title">⚠️ 오류 메시지</div>
      <div class="error-content">{{ errorMessage }}</div>
    </div>
  </aside>
  </template>

  <script setup>
  import { computed } from 'vue'
  import { useLogStore } from '@/stores/LogStore'

  const props = defineProps({
    isLoading: { type: Boolean, default: false },
    moveCount: { type: Number, default: 0 },
    exitedCarsCount: { type: Number, default: 0 },
    errorMessage: { type: String, default: '' }
  })

  const logStore = useLogStore()
  const planSteps = computed(() => logStore.steps)
  const planCurrent = computed(() => logStore.currentStep)
  const planTotal = computed(() => logStore.totalSteps)
  const planCurrentDisplay = computed(() => (logStore.currentStep >= 0 ? logStore.currentStep + 1 : 0))
  </script>

  <style scoped>
  .aside { display: flex; flex-direction: column; gap: 14px; }

  .card { background: #fff; border: 1px solid #e9ecef; border-radius: 12px; padding: 16px; box-shadow: 0 2px 4px rgba(0,0,0,.05); }
  .card-title { font-weight: 700; margin-bottom: 12px; font-size: 15px; color: #333; }

  .controls { margin-bottom: 12px; }
  .control-btn { display:flex; align-items:center; justify-content:center; border-radius:12px; padding:12px 14px; background:#e7f5ff; border:1px solid #d0ebff; min-height:36px; font-size:13px; font-weight:600; color:#1c7ed6; cursor:pointer; transition:all .3s ease; }
  .control-btn:hover:not(:disabled){ background:#d0ebff; transform: translateY(-1px); }
  .control-btn:disabled{ background:#f8f9fa; color:#adb5bd; border-color:#f1f3f5; cursor:not-allowed; transform:none; }
  .control-btn--step{ background:#ebfbee; color:#099268; border-color:#c3fae8; }
  .control-btn--step:hover:not(:disabled){ background:#c3fae8; transform: translateY(-1px); }

  .stats { display:grid; grid-template-columns: 1fr 1fr; gap:10px; }
  .stat { display:flex; align-items:center; justify-content:space-between; border-radius:12px; padding:12px 14px; background:#f8f9fa; border:1px solid #f1f3f5; min-height:36px; }
  .stat .label{ font-size:13px; color:#495057; }
  .stat .value{ font-size:15px; letter-spacing:.2px; }
  .stat--moves{ background:#e7f5ff; border-color:#d0ebff; }
  .stat--moves .label, .stat--moves .value{ color:#1c7ed6; }
  .stat--steps{ background:#fff5f5; border-color:#ffc9c9; }
  .stat--steps .label, .stat--steps .value{ color:#e03131; }
  .stat--current{ background:#ebfbee; border-color:#c3fae8; }
  .stat--current .label, .stat--current .value{ color:#099268; }
  .stat--exited{ background:#f8f0ff; border-color:#e5dbff; }
  .stat--exited .label, .stat--exited .value{ color:#5f3dc4; }

  .path-controls{ margin-bottom:12px; }
  .path-progress{ display:flex; align-items:center; gap:12px; margin-bottom:12px; }
  .progress-bar{ flex:1; height:6px; background:#f1f3f5; border-radius:3px; overflow:hidden; }
  .progress-fill{ height:100%; background:#1c7ed6; transition: width .3s ease; }
  .progress-text{ font-weight:600; color:#1c7ed6; font-size:13px; }
  .logs{ list-style:none; padding:0; margin:0; display:grid; gap:6px; font-size:13px; max-height:300px; overflow-y:auto; }
  .logs li{ display:flex; gap:8px; padding:8px 10px; border-radius:6px; cursor:pointer; transition:all .2s ease; align-items:flex-start; }
  .log-future{ background:#f8f9fa; color:#6c757d; }
  .log-current{ background:#e7f5ff; color:#1c7ed6; border:1px solid #d0ebff; }
  .log-completed{ background:#ebfbee; color:#099268; border:1px solid #c3fae8; }
  .log-number{ font-weight:600; font-size:11px; background: rgba(255,255,255,.8); color:#495057; padding:2px 6px; border-radius:10px; min-width:20px; text-align:center; flex-shrink:0; }
  .log-content{ flex:1; line-height:1.3; }
  .no-path{ color:#6c757d; font-size:13px; }

  .error-card { background:#fff5f5; border-color:#ffc9c9; }
  .error-card .card-title { color:#e03131; }
  .error-content { color:#e03131; font-size:13px; padding:8px 12px; background:#ffe0e0; border-radius:6px; border:1px solid #ffc9c9; }
  </style>