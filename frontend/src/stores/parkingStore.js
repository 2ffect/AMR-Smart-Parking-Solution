// src/stores/parkingStore.js
import { defineStore } from 'pinia'
import axios from 'axios'

const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000' // EC2 서버 주소

export const useParkingStore = defineStore('parking', {
  state: () => ({
    cars: [],
    spots: [],
    logs: [],
    selectedCar: null,
  }),

  actions: {
    async fetchCars() {
      const res = await axios.get(`${API_BASE_URL}/parking/api/cars`)
      this.cars = res.data
    },

    async fetchSpots() {
      const res = await axios.get(`${API_BASE_URL}/parking/api/spots`)
      this.spots = res.data.map(s => ({
        id: s.id,
        occupied: s.occupied,
        car: this.cars.find(c => c.spot === s.id) || null,
      }))
    },

    appendLog(message) {
      const now = new Date()
      const timeStr = now.toTimeString().slice(0, 5)
      this.logs.unshift(`${timeStr} - ${message}`)
      if (this.logs.length > 5) this.logs = this.logs.slice(0, 5)
    },

    selectCar(car) {
      this.selectedCar = car
    },
  },
})
