<<<<<<< HEAD
<<<<<<< HEAD
// // parkingStore.js
// import { defineStore } from 'pinia'
// import axios from 'axios'

// const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

// export const useParkingStore = defineStore('parking', {
//   state: () => ({
//     cars: [],
//     spots: [],
//     logs: [],
//     selectedCar: null,
//   }),

//   actions: {
//     // 차량 목록 가져오기
//     async fetchCars() {
//       try {
//         const res = await axios.get(`${API_BASE_URL}/parking/api/cars`)
//         this.cars = res.data
//         console.log('[fetchCars] 차량 정보 로드 성공')
//       } catch (err) {
//         console.error('[fetchCars] 차량 정보 로드 실패:', err)
//       }
//     },

//     // 주차면 목록 + 차량 정보 포함하여 가져오기
//     async fetchSpots() {
//       try {
//         const res = await axios.get(`${API_BASE_URL}/parking/api/spots`)
//         this.spots = res.data.map(spot => {
//           const car = this.cars.find(c => c.spot_id === spot.id)
//           return {
//             ...spot,
//             car: car || null,
//           }
//         })
//         console.log('[fetchSpots] 주차면 정보 로드 성공')
//       } catch (err) {
//         console.error('[fetchSpots] 주차면 정보 로드 실패:', err)
//       }
//     },

//     // 로그 추가 (최대 10개 유지)
//     appendLog(message) {
//       const now = new Date()
//       const timeStr = now.toTimeString().slice(0, 8) // HH:MM:SS 형식
//       this.logs.unshift(`${timeStr} - ${message}`)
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


=======
>>>>>>> 5257190 (local 개발환경 구성)
// parkingStore.js
import { defineStore } from 'pinia'
import axios from 'axios'

<<<<<<< HEAD
<<<<<<< HEAD
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'
=======
// import { ref, computed } from 'vue'
// import { defineStore } from 'pinia'

// export const useCounterStore = defineStore('counter', () => {
//   const count = ref(0)
//   const doubleCount = computed(() => count.value * 2)
//   function increment() {
//     count.value++
//   }

//   return { count, doubleCount, increment }
// })


// 테스트 더미코드
import { defineStore } from 'pinia'
>>>>>>> a7cc522 (update:폴더수정)
=======
// const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

const API_BASE_URL = 'http://localhost:8000'
>>>>>>> 5257190 (local 개발환경 구성)
=======
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

// const API_BASE_URL = 'http://localhost:8000'
>>>>>>> 059d8fb (Front build)

export const useParkingStore = defineStore('parking', {
  state: () => ({
    cars: [],
    spots: [],
    logs: [],
    selectedCar: null,
  }),

  actions: {
<<<<<<< HEAD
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
=======
    fetchCars() {
      // 🚗 더미 차량 데이터 (입차된 차량)
      this.cars = [
        { car_number: '12가3456', car_type: 'SUV', status: '입차', spot: 'A3', entry_time: '09:30' },
        { car_number: '78나9012', car_type: '세단', status: '입차', spot: 'B2', entry_time: '10:32' },
        { car_number: '34다5678', car_type: 'SUV', status: '입차', spot: 'C1', entry_time: '09:45' },
        { car_number: '90라1234', car_type: '세단', status: '입차', spot: 'A1', entry_time: '07:45' },
        { car_number: '23바4567', car_type: '세단', status: '입차', spot: 'A5', entry_time: '10:00' },
        { car_number: '89사0123', car_type: 'SUV', status: '입차', spot: 'C3', entry_time: '08:30' },
        { car_number: '45아6789', car_type: '세단', status: '입차', spot: 'C4', entry_time: '09:15' },
        { car_number: '67차8901', car_type: 'SUV', status: '입차', spot: 'D2', entry_time: '07:20' },
        { car_number: '01카2345', car_type: '세단', status: '입차', spot: 'D3', entry_time: '08:45' },
        { car_number: '83마4567', car_type: 'SUV', status: '입차', spot: 'D4', entry_time: '09:30' },
        { car_number: '56가7890', car_type: 'SUV', status: '입차', spot: 'B4', entry_time: '09:00' },
      ]
    },

    fetchSpots() {
      // 🅿️ 16개 주차면 생성 (A1~A4, B1~B4, C1~C4, D1~D4)
      const rows = ['A', 'B', 'C', 'D']
      this.spots = []
      for (let row of rows) {
        for (let i = 1; i <= 4; i++) {
          const spotId = `${row}${i}`
          const foundCar = this.cars.find(car => car.spot === spotId)
          this.spots.push({
            id: spotId,
            occupied: !!foundCar,
            car: foundCar || null,
          })
        }
      }
    },

    appendLog(message) {
      const now = new Date()
      const timeStr = now.toTimeString().slice(0, 5)
      this.logs.unshift(`${timeStr} - ${message}`)
      if (this.logs.length > 5) this.logs = this.logs.slice(0, 5)
    },

>>>>>>> a7cc522 (update:폴더수정)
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
