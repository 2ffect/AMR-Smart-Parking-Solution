<!-- src/views/HomeView.vue -->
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

onMounted(async () => {
  // 초기 데이터 로딩(새로고침 시에도 유지용)
  await Promise.all([
    store.fetchCars(),
    store.fetchSpots(),
    store.fetchLogs(),
  ])

  // Socket.IO 연결
  socket = io('http://i13a207.p.ssafy.io:8000', {
    transports: ['websocket']
  })

  // // 로컬 개발용 SocketIO 연결
  // socket = io('http://localhost:8000', { 
  //   transports: ['websocket'] 
  // })

  // 이벤트 핸들러
  socket.on('connect', () => {
    console.log('[SocketIO] 서버에 연결됨')
    // 새로고침 직후 연결되면 서버에 최신 상태 요청
    socket.emit('request_update')
  })

  socket.on('update_cars', () => {
    // 서버가 변경을 알려주면 HTTP로 동기화 (일관성 유지)
    store.fetchCars()
  })

  socket.on('update_spots', () => {
    store.fetchSpots()
  })

  socket.on('update_logs', () => {
    store.fetchLogs()
  })

  socket.on('disconnect', () => {
    console.warn('[SocketIO] 연결 종료됨')
  })

  socket.on('plan_created', (payload) => {
    console.log('[SocketIO] 플랜 생성:', payload);
  })

  socket.on('new_car_detected', (payload) => {
    console.log('[SocketIO] 신규 차량 감지:', payload);
  })
})



onBeforeUnmount(() => {
  if (socket) socket.disconnect()
})
</script>