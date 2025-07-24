<template>
  <div class="sidebar-info">
    <h2 class="sidebar-title">주차장 요약</h2>

    <div class="summary-box">
      <div><strong>총 주차면:</strong> {{ store.spots.length }}</div>
      <div><strong>현재 주차:</strong> {{ parkedCount }}</div>
      <div><strong>빈 자리:</strong> {{ emptyCount }}</div>
      <div><strong>점유율:</strong> {{ occupancyRate }}%</div>
    </div>

    <h3 class="recent-title">최근 입출차</h3>
    <ul class="log-list">
      <li v-for="(log, idx) in store.logs.slice(-5).reverse()" :key="idx">
        {{ log }}
      </li>
    </ul>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import '@/assets/SidebarInfo.css'

const store = useParkingStore()
const parkedCount = computed(() => store.cars.filter(c => c.status === '입차').length)
const emptyCount = computed(() => store.spots.length - parkedCount.value)
const occupancyRate = computed(() =>
  store.spots.length ? ((parkedCount.value / store.spots.length) * 100).toFixed(1) : 0
)
</script>
