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
/* 영역 레이아웃 */
.aside {
  top: 24px;
  align-self: start;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 카드 통일 스타일 */
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px;
  box-shadow: var(--shadow-sm);
}
.card-title {
  font-weight: 700;
  margin-bottom: 12px;
  font-size: 16px;
  color: var(--text);
}

/* ===== 지표 카드 ===== */
.stats {
  display: grid;
  grid-template-columns: 1fr 1fr; /* 2 × 2 */
  gap: 10px;
}
.stat {
  display:flex; align-items:center; justify-content:space-between;
  border-radius: 12px; padding:12px 14px;
  background: var(--surface-2); border:1px solid var(--border);
  min-height: 40px;
  transition: box-shadow .2s ease, transform .1s ease;
}
.stat:hover { box-shadow: var(--shadow-xs); transform: translateY(-1px); }
.stat .label { font-size: 13px; color: var(--muted); }
.stat .value { font-size: 15px; letter-spacing: .2px; color: var(--text); }

/* 항목별 포인트 컬러 */
.stat--total { background: #e7f5ff; border-color:#d0ebff; }
.stat--total .label, .stat--total .value { color: var(--brand); }

.stat--current { background:#fff5f5; border-color:#ffc9c9; }
.stat--current .label, .stat--current .value { color: var(--danger); }

.stat--empty { background:#ebfbee; border-color:#c3fae8; }
.stat--empty .label, .stat--empty .value { color: var(--success); }

.stat--rate { background:#f8f0ff; border-color:#e5dbff; }
.stat--rate .label, .stat--rate .value { color:#5f3dc4; }

/* ===== 로그 ===== */
.logs { list-style:none; padding:0; margin:0; display:grid; gap:6px; font-size:13px; }
.logs li{
  padding:8px 10px; border-radius:10px; background: var(--surface-2);
  border:1px solid var(--border); color: var(--text);
}
</style>
