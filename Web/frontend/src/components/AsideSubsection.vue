<!-- AsideSubsection.vue - 좌측 메뉴바  -->
<template>

  <div class="aside-subsection">
    <div class="section-title">
      <span class="icon">🄹️</span> 주차장 관리
    </div>

    <div class="stats">
      <div class="stat-item total">
        <div>총 주차면</div>
        <div>{{ store.spots.length }}</div>
      </div>
      <div class="stat-item current">
        <div>현재 주차</div>
        <div>{{ parkedCount }}</div>
      </div>
      <div class="stat-item empty">
        <div>빈 자리</div>
        <div>{{ emptyCount }}</div>
      </div>
      <div class="stat-item rate">
        <div>점유율</div>
        <div>{{ occupancyRate }}%</div>
      </div>
    </div>
        
    <div class="logs-section">
      <div class="logs-title">최근 입/출차</div>
        <ul class="logs-list">
          <li v-for="(log, idx) in store.logs" :key="idx">
            <template v-if="(log.action_type ?? log.type) === 'move'">
              {{ log.label }} - {{ log.car_number }} ({{ log.time }})
            </template>
            <template v-else>
              {{ log.label }} - {{ log.car_number }} @{{ log.spot }} ({{ log.time }})
            </template>
          </li>
        </ul>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'

const store = useParkingStore()

const parkedCount = computed(() => store.cars.filter(c => c.status === '입차').length)
const emptyCount = computed(() => store.spots.length - parkedCount.value)
const occupancyRate = computed(() =>
  store.spots.length ? ((parkedCount.value / store.spots.length) * 100).toFixed(1) : 0
)
</script>

<style scoped>
.aside-subsection {
  width: 280px;
  background-color: #f8f9fa;
  padding: 20px;
  border-right: 1px solid #dee2e6;
  height: 100%;
  box-sizing: border-box;
}

.section-title {
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
}

.section-title .icon {
  margin-right: 8px;
  font-size: 20px;
}

.stats {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.stat-item {
  background-color: #fff;
  border-radius: 8px;
  padding: 12px;
  font-weight: 600;
  display: flex;
  justify-content: space-between;
  border-left: 4px solid #adb5bd;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
}

.stat-item.total {
  border-left-color: #228be6;
  color: #228be6;
}
.stat-item.current {
  border-left-color: #fa5252;
  color: #fa5252;
}
.stat-item.empty {
  border-left-color: #40c057;
  color: #40c057;
}
.stat-item.rate {
  border-left-color: #845ef7;
  color: #845ef7;
}

.logs-section {
  margin-top: 30px;
}

.logs-title {
  font-weight: bold;
  margin-bottom: 8px;
  font-size: 14px;
}

.logs-list {
  list-style: none;
  padding-left: 0;
  font-size: 13px;
  color: #495057;
}

.logs-list li {
  margin-bottom: 4px;
}
</style>


