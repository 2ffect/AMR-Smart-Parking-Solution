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


// parkingStore.js
import { defineStore } from 'pinia'
import axios from 'axios'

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
