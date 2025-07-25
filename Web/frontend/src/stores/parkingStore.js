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

export const useParkingStore = defineStore('parking', {
  state: () => ({
    cars: [],
    spots: [],
    logs: [],
    selectedCar: null,
  }),

  actions: {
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

    selectCar(car) {
      this.selectedCar = car
    },
  },
})
