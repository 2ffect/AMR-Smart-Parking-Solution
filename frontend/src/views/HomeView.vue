<!-- HomeView.vue -->
<template>
  <Frame />
</template>

<script setup>
import Frame from '@/components/Frame.vue'
import { useParkingStore } from '@/stores/parkingStore'
import { onMounted, onBeforeUnmount } from 'vue'
import { io } from 'socket.io-client'

const store = useParkingStore()
let socket = null

onMounted(() => {
  store.fetchCars()
  store.fetchSpots()

  // Socket.IO 연결
  socket = io('ws://i13a207.p.ssafy.io:8000', {
    transports: ['websocket'], // 명시적으로 WebSocket 사용
  })

  socket.on('connect', () => {
    console.log('[SocketIO] 서버에 연결됨')
    store.appendLog('서버에 WebSocket 연결됨')

    // 연결되자마자 서버에 데이터 요청
    socket.emit('request_update')
  })

  socket.on('update_cars', (data) => {
    console.log('[update_cars] 수신:', data)
    store.fetchCars()
  })

  socket.on('update_spots', (data) => {
    console.log('[update_spots] 수신:', data)
    store.fetchSpots()
  })

  socket.on('update_logs', (logs) => {
    console.log('[update_logs] 수신:', logs)
    store.logs = logs  // 최근 입출차 로그 갱신
  })

  socket.on('disconnect', () => {
    console.warn('[SocketIO] 연결 종료됨')
  })
})

onBeforeUnmount(() => {
  if (socket) {
    socket.disconnect()
  }
})
</script>