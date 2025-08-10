import { defineStore } from 'pinia'
import axios from 'axios'

export const useParkingStore = defineStore('parking', {
  state: () => ({
    cars: [],
    logs: [],
    spots: [],
    selectedCar: null,
  }),
  actions: {
    // 차량 선택
    selectCar(car) {
      this.selectedCar = car
    },
    clearSelectedCar() {
      this.selectedCar = null
    },
    // 차량 정보 조회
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

    // 주차면 상태 조회
    async fetchSpots(apiBaseUrl) {
      try {
        const res = await axios.get(`${apiBaseUrl}/parking/spots/`)
        this.spots = res.data
      } catch (error) {
        this.appendLog('주차면 목록 불러오기 실패: ' + error.message)
      }
    },

    // 로그 기록
    appendLog(message) {
      const time = new Date().toLocaleTimeString()
      this.logs.push(`[${time}] ${message}`)
    }
  }
})
