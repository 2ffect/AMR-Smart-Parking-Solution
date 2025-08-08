// parkingStore.js
import { defineStore } from 'pinia'
import axios from 'axios'

// const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

const API_BASE_URL = 'http://localhost:8000'

export const useParkingStore = defineStore('parking', {
  state: () => ({
    cars: [],
    spots: [],
    logs: [],
    selectedCar: null,
  }),

  actions: {
    // 차량 목록 가져오기
    async fetchCars() {
      try {
        const res = await axios.get(`${API_BASE_URL}/parking/api/cars`)
        this.cars = res.data
        console.log('[fetchCars] 차량 정보 로드 성공')
      } catch (err) {
        console.error('[fetchCars] 차량 정보 로드 실패:', err)
      }
    },

    // 주차면 목록 + 차량 정보 포함하여 가져오기
    async fetchSpots() {
      try {
        const res = await axios.get(`${API_BASE_URL}/parking/api/spots`)
        this.spots = res.data.map(spot => {
          const car = this.cars.find(c => c.spot_id === spot.id)
          return {
            ...spot,
            car: car || null,
          }
        })
        console.log('[fetchSpots] 주차면 정보 로드 성공')
      } catch (err) {
        console.error('[fetchSpots] 주차면 정보 로드 실패:', err)
      }
    },

    // 로그 가져오기
    async fetchLogs() {
      try {
        const res = await axios.get(`${API_BASE_URL}/parking/api/logs`)
        this.logs = res.data
        console.log('[fetchLogs] 입출차 로그 로드 성공')
      } catch (err) {
        console.error('[fetchLogs] 입출차 로그 로드 실패:', err)
      }
    },

    // 로그 추가 (최대 10개 유지)
    appendLog(message) {
      this.logs.unshift(message)
      if (this.logs.length > 10) {
        this.logs = this.logs.slice(0, 10)
      }
    },

    // 차량 선택
    selectCar(car) {
      this.selectedCar = car
    },
  },
})

// // parkingStore.js - 로컬 개발용
// import { defineStore } from 'pinia'

// export const useParkingStore = defineStore('parking', {
//   state: () => ({
//     cars: [],
//     spots: [],
//     logs: [],
//     selectedCar: null,
//   }),

//   actions: {
//     // 차량 목록 가져오기 (더미)
//     async fetchCars() {
//       this.cars = [] // 빈칸 테스트라 차량 없음
//       console.log('[fetchCars] 더미 차량 정보 로드 완료')
//     },

//     // 주차면 목록 가져오기 (더미)
//     async fetchSpots() {
//       // A1~C4 총 12칸
//       const dummySpots = [
//         { id: 1, spot_code: 'A1', occupied: false },
//         { id: 2, spot_code: 'A2', occupied: false },
//         { id: 3, spot_code: 'A3', occupied: false },
//         { id: 4, spot_code: 'B1', occupied: false },
//         { id: 5, spot_code: 'B2', occupied: false },
//         { id: 6, spot_code: 'B3', occupied: false },
//         { id: 7, spot_code: 'C1', occupied: false },
//         { id: 8, spot_code: 'C2', occupied: false },
//         { id: 9, spot_code: 'C3', occupied: false },
//       ]

//       // 차량 정보 매핑 (현재는 전부 빈칸)
//       this.spots = dummySpots.map(spot => ({
//         ...spot,
//         car: null,
//         robot_present: false, // 로봇 표시 필드도 미리 추가
//       }))

//       console.log('[fetchSpots] 더미 주차면 정보 로드 완료')
//     },

//     // 로그 더미
//     async fetchLogs() {
//       this.logs = [
//         '10:00:00 - 시스템 시작',
//         '10:05:12 - 더미 데이터 로드',
//       ]
//       console.log('[fetchLogs] 더미 로그 로드 완료')
//     },

//     // 로그 추가
//     appendLog(message) {
//       this.logs.unshift(message)
//       if (this.logs.length > 10) {
//         this.logs = this.logs.slice(0, 10)
//       }
//     },

//     // 차량 선택
//     selectCar(car) {
//       this.selectedCar = car
//     },
//   },
// })
