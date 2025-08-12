<!-- src/components/AsideSubsection.vue -->
<template>
  <aside class="aside">
    <div class="card">
      <div class="card-title">🅹 주차장 관리</div>

      <div class="stats">
        <div class="stat stat--total">
          <span class="label">총 주차면</span>
          <strong class="value">{{ (store.spots.length - 2) }} </strong>
        </div>
        <div class="stat stat--current">
          <span class="label">현재 주차</span>
          <strong class="value">{{ parkedCount }}</strong>
        </div>
        <div class="stat stat--empty">
          <span class="label">빈 자리</span>
          <strong class="value">{{ emptyCount }}</strong>
        </div>
        <div class="stat stat--rate">
          <span class="label">점유율</span>
          <strong class="value">{{ occupancyRate }}%</strong>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-title">최근 입/출차</div>
      <ul class="logs">
        <li v-for="(log, idx) in store.logs.slice(0,10)" :key="idx">
          <template v-if="(log.action_type ?? log.type) === 'move'">
            {{ log.label }} - {{ log.car_number }} ({{ log.time }})
          </template>
          <template v-else>
            {{ log.label }} - {{ log.car_number }} @{{ log.spot }} ({{ log.time }})
          </template>
        </li>
      </ul>
    </div>
    <div class="Clock">
      <ClockBox />
    </div>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import ClockBox from './ClockBox.vue' 

const store = useParkingStore()

const parkedCount = computed(() => store.cars.filter(c => c.status === '입차').length)
const emptyCount = computed(() => (store.spots.length) - 2 - parkedCount.value)
const occupancyRate = computed(() =>
  store.spots.length ? ((parkedCount.value / (store.spots.length - 2)) * 100).toFixed(1) : 0
)
</script>

<style scoped>
/* 색상 정의 (MainSubsection와 동일 팔레트) */
:root {
  --green:#38d9a9;   /* 빈자리/가능 */
  --red:#fa5252;     /* 점유/현재 */
  --gray:#ced4da;    /* 타인 점유(비활성) */
  --ink:#212529;
}

/* 사이드 영역 고정 */
.aside { top: 24px; align-self: start; display: flex; flex-direction: column; gap: 14px; }

.card { background:#fff; border:1px solid #e9ecef; border-radius:12px; padding:16px; }
.card-title { font-weight: 700; margin-bottom: 12px; font-size: 15px; }

/* ===== 지표 카드 ===== */
.stats {
  display: grid;
  grid-template-columns: 1fr 1fr; /* 2 × 2 */
  gap: 10px;
}
.stat {
  display:flex; align-items:center; justify-content:space-between;
  border-radius:12px; padding:12px 14px;
  background:#f8f9fa; border:1px solid #f1f3f5;
  min-height: 36px;   /* ✅ 조금 더 크게 */
}
.stat .label { font-size: 13px; color:#495057; }
.stat .value { font-size: 15px; letter-spacing: .2px; }

/* 항목별 포인트 컬러 */
.stat--total { background: #e7f5ff; border-color:#d0ebff; }
.stat--total .label, .stat--total .value { color:#1c7ed6; }

.stat--current { background:#fff5f5; border-color:#ffc9c9; }
.stat--current .label, .stat--current .value { color:#e03131; }

.stat--empty { background:#ebfbee; border-color:#c3fae8; }
.stat--empty .label, .stat--empty .value { color:#099268; }

.stat--rate { background:#f8f0ff; border-color:#e5dbff; }
.stat--rate .label, .stat--rate .value { color:#5f3dc4; }

/* ===== 로그 ===== */
.logs { list-style:none; padding:0; margin:0; display:grid; gap:6px; font-size:13px; }
</style>