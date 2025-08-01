import { defineStore } from 'pinia'
import axios from 'axios'

export const useParkingStore = defineStore('parking', {
  state: () => ({
    cars: [],
    logs: [],
  }),
  actions: {
    async fetchCars(apiBaseUrl) {
      try {
        const res = await axios.get(`${apiBaseUrl}/parking/cars/`)
        this.cars = res.data.map(car => ({
          ...car,
          status: car.status === '입차' ? '입차' : '출차'
        }))
      } catch (error) {
        this.appendLog('차량 목록 불러오기 실패: ' + error.message)
      }
    },
    appendLog(message) {
      const time = new Date().toLocaleTimeString()
      this.logs.push(`[${time}] ${message}`)
    }
  }
})
