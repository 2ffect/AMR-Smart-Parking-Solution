<template>
  <Frame />
</template>

<script setup>
import Frame from '@/components/Frame.vue'
import { useParkingStore } from '@/stores/parkingStore'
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
})
</script>