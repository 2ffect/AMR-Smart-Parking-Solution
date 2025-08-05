<<<<<<< HEAD
<!-- HomeView.vue -->
=======
>>>>>>> a7cc522 (update:폴더수정)
<template>
  <Frame />
</template>

<script setup>
import Frame from '@/components/Frame.vue'
import { useParkingStore } from '@/stores/parkingStore'
<<<<<<< HEAD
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

  socket.on('update_logs', (logs) => {
    store.logs = logs
  })

  socket.on('disconnect', () => {
    console.warn('[SocketIO] 연결 종료됨')
  })
})

onBeforeUnmount(() => {
  if (socket) socket.disconnect()
=======
import { onMounted } from 'vue'

const store = useParkingStore()

onMounted(() => {
  store.fetchCars()
  store.fetchSpots()

  const socket = new WebSocket('ws://i13a207.p.ssafy.io:8000/ws/parking/')
  socket.onmessage = (event) => {
    const message = event.data
    store.appendLog(message)
    store.fetchCars()
  }
>>>>>>> a7cc522 (update:폴더수정)
})
</script>