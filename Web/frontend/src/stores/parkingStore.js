// parkingStore.js
import { defineStore } from 'pinia'
import axios from 'axios'

const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'
// const API_BASE_URL = 'http://localhost:8000'

export const useParkingStore = defineStore('parking', {
  state: () => ({
    cars: [],
    spots: [],
    logs: [],
    selectedCar: null,
    robotSpotCode: null,
    movingCar: null,
    movingTarget: null,
    _robotPoller: null,         
  }),

  actions: {
    // Car 정규화: entry_time 확보, spot_id 숫자화
    normalizeCar(raw) {
      if (!raw || typeof raw !== 'object') return null

      // entry_time이 없으면 created_at 사용 (둘 다 없으면 null)
      const entry_time = raw.entry_time || raw.created_at || null

      // spot/spot_id가 어디로 오든 spot_id에 숫자로 정규화
      const spot_id =
        raw.spot_id != null
          ? Number(raw.spot_id)
          : raw.spot != null
          ? Number(raw.spot)
          : null
    
      return {
        ...raw,
        entry_time,
        spot_id,
      }
    },

    // 모든 스팟의 로봇 위치정보 제거 
    clearRobotPresence() {
      this.spots = this.spots.map(s => ({ ...s, robot_present: false }))
    },

    // spot_code로 로봇 위치 반영 (없으면 null로 제거)
    setRobotByCode(code) {
      this.robotSpotCode = code || null
      this.spots = this.spots.map(s => ({
        ...s,
        robot_present: this.robotSpotCode ? (s.spot_code === this.robotSpotCode) : false
      }))
    },

    // 차량 목록 가져오기
    async fetchCars() {
      try {
        const res = await axios.get(`${API_BASE_URL}/parking/api/cars`)
        const raw = Array.isArray(res.data) ? res.data : []

        this.cars = raw.map(r => {
          // created_at이 'YYYY-MM-DD HH:MM:SS' 또는 ISO일 수 있음 → 공통 파싱
          const created_at = r.created_at ?? r.createdAt ?? null

          // 날짜/시간 파생
          let entry_date = ''
          let entry_hhmm = ''

          if (typeof created_at === 'string' && created_at) {
            // 공백 또는 'T' 구분 모두 대응
            const [datePart, timePartRaw] = created_at.split(/[ T]/)
            entry_date = datePart || ''
            const hhmm = (timePartRaw || '').slice(0,5) // HH:MM
            entry_hhmm = hhmm || ''
          }

          // 시간은 API에서 주는 entry_time 우선, 없으면 created_at에서 파생
          if (!entry_hhmm) {
            const t = r.entry_time ?? r.entryTime ?? ''
            entry_hhmm = typeof t === 'string' && t.includes(':') ? t.slice(0,5) : ''
          }

          // spot_id 정규화
          const spot_id =
            r.spot_id != null ? Number(r.spot_id)
            : r.spot != null   ? Number(r.spot)
            : r.current_spot_id != null ? Number(r.current_spot_id)
            : null

          return {
            ...r,
            created_at,
            entry_time: r.entry_time ?? r.entryTime ?? entry_hhmm, // 그대로 유지 + 보강
            entry_date,
            entry_hhmm,
            spot_id,
          }
        })

        console.log('[fetchCars] 차량 정보 로드 성공')
      } catch (err) {
        console.error('[fetchCars] 차량 정보 로드 실패:', err)
      }
    },

    // 주차면 목록 + 차량 정보 포함하여 가져오기
    async fetchSpots() {
      try {
        const res = await axios.get(`${API_BASE_URL}/parking/api/spots`)
        const spots = Array.isArray(res.data) ? res.data : []

        // 이동 중이거나 이미 소켓으로 최신 위치를 갖고 있다면 그대로 유지
        // 초기 로드 등에서만 DB의 로봇 위치를 사용
        const robotSpot = spots.find(s => s.robot)
        if (!this.movingCar && !this.robotSpotCode) {
           this.robotSpotCode = robotSpot ? robotSpot.spot_code : null
        }

        this.spots = spots.map(spot => {
          const car = this.cars.find(c => c.spot_id === spot.id)
          return {
            ...spot,
            car: car || null,
            robot_present: this.robotSpotCode === spot.spot_code,
          }
        })

        console.log('[fetchSpots] 주차면 정보 로드 성공 (ENTRY/EXIT 포함)')
      } catch (err) {
        console.error('[fetchSpots] 주차면 정보 로드 실패:', err)
      }
    },

    // 로봇 위치만 가볍게 갱신(소켓 백업/초기용)
    async fetchRobot() {
      try {
        const res = await axios.get(`${API_BASE_URL}/parking/api/spots`)
        const spots = Array.isArray(res.data) ? res.data : []
        const robotSpot = spots.find(s => s.robot)
        if (this.movingCar) return // 이동 모션 중엔 폴링으로 덮어쓰지 않음
        this.setRobotByCode(robotSpot ? robotSpot.spot_code : null)
      } catch (err) {
        console.error('[fetchRobot] 로봇 위치 갱신 실패:', err)
      }
    },

    // 로봇 위치 폴링 시작/중지
    startRobotPolling(intervalMs = 1200) {
      if (this._robotPoller) return
      this._robotPoller = setInterval(() => this.fetchRobot(), intervalMs)
    },
    stopRobotPolling() {
      if (!this._robotPoller) return
      clearInterval(this._robotPoller)
      this._robotPoller = null
    },

    // 로그 가져오기
    async fetchLogs() {
      try {
        const res = await axios.get(`${API_BASE_URL}/parking/api/logs`)
        this.logs = Array.isArray(res.data) ? res.data : []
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

    startMovingCar({ car_number, target }) {
      this.movingCar = { car_number }
      this.movingTarget = target || null
    },
    finishMovingCar() {
      this.movingCar = null
      this.movingTarget = null
    },
  },
})


// // parkingStore.js - 로컬 개발용
// import { defineStore } from 'pinia'
// import axios from 'axios'

// const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'
// // const API_BASE_URL = 'http://localhost:8000'

// export const useParkingStore = defineStore('parking', {
//   state: () => ({
//     cars: [],
//     spots: [],
//     logs: [],
//     selectedCar: null,
//     robotSpotCode: null,
//     movingCar: null,
//     movingTarget: null,
//   }),

//   actions: {
//     // Car 정규화: entry_time 확보, spot_id 숫자화
//     normalizeCar(raw) {
//       if (!raw || typeof raw !== 'object') return null

//       // entry_time이 없으면 created_at 사용 (둘 다 없으면 null)
//       const entry_time = raw.entry_time || raw.created_at || null

//       // spot/spot_id가 어디로 오든 spot_id에 숫자로 정규화
//       // (백엔드가 spot_id를 주면 그 값, 없고 spot이 id라면 그 값 사용)
//       const spot_id =
//         raw.spot_id != null
//           ? Number(raw.spot_id)
//           : raw.spot != null
//           ? Number(raw.spot)
//           : null
    
//       return {
//         ...raw,
//         entry_time,
//         spot_id,
//       }
//     },

//     // 모든 스팟의 로봇 위치정보 제거 
//     clearRobotPresence() {
//       // this.spots.forEach(s => { s.robot_present = false})
//       this.spots = this.spots.map(s => ({ ...s, robot_present: false }))
//     },

//     // spot_code로 로봇 위치 반영 (없으면 null로 제거)
//     setRobotByCode(code) {
//       this.robotSpotCode = code || null
//       // this.clearRobotPresence()
//       // if (!code) return
//       // const hit = this.spots.find(s => s.spot_code === code)
//       // if (hit) hit.robot_present = true
//       this.spots = this.spots.map(s => ({
//         ...s,
//         robot_present: this.robotSpotCode ? (s.spot_code === this.robotSpotCode) : false
//       }))
//     },

//     // 차량 목록 가져오기
//     async fetchCars() {
//       try {
//         const res = await axios.get(`${API_BASE_URL}/parking/api/cars`)
//         const raw = Array.isArray(res.data) ? res.data : []

//         this.cars = raw.map(r => {
//           // created_at이 'YYYY-MM-DD HH:MM:SS' 또는 ISO일 수 있음 → 공통 파싱
//           const created_at = r.created_at ?? r.createdAt ?? null

//           // 날짜/시간 파생
//           let entry_date = ''
//           let entry_hhmm = ''

//           if (typeof created_at === 'string' && created_at) {
//             // 공백 또는 'T' 구분 모두 대응
//             const [datePart, timePartRaw] = created_at.split(/[ T]/)
//             entry_date = datePart || ''
//             const hhmm = (timePartRaw || '').slice(0,5) // HH:MM
//             entry_hhmm = hhmm || ''
//           }

//           // 시간은 API에서 주는 entry_time 우선, 없으면 created_at에서 파생
//           if (!entry_hhmm) {
//             const t = r.entry_time ?? r.entryTime ?? ''
//             entry_hhmm = typeof t === 'string' && t.includes(':') ? t.slice(0,5) : ''
//           }

//           // spot_id 정규화
//           const spot_id =
//             r.spot_id != null ? Number(r.spot_id)
//             : r.spot != null   ? Number(r.spot)
//             : r.current_spot_id != null ? Number(r.current_spot_id)
//             : null

//           return {
//             ...r,
//             created_at,
//             entry_time: r.entry_time ?? r.entryTime ?? entry_hhmm, // 그대로 유지 + 보강
//             entry_date,
//             entry_hhmm,
//             spot_id,
//           }
//         })

//         console.log('[fetchCars] 차량 정보 로드 성공')
//       } catch (err) {
//         console.error('[fetchCars] 차량 정보 로드 실패:', err)
//       }
//     },

//     // 주차면 목록 + 차량 정보 포함하여 가져오기
//     async fetchSpots() {
//       try {
//         const res = await axios.get(`${API_BASE_URL}/parking/api/spots`)
//         const spots = Array.isArray(res.data) ? res.data : []
//         // const robotSpot = spots.find(s => s.robot)
//         // this.robotSpotCode = robotSpot ? robotSpot.spot_code : null

//         // 이동 중이거나 이미 소켓으로 최신 위치를 갖고 있다면 그대로 유지
//         // 초기 로드 등에서만 DB의 로봇 위치를 사용
//         const robotSpot = spots.find(s => s.robot)
//         if (!this.movingCar && !this.robotSpotCode) {
//            this.robotSpotCode = robotSpot ? robotSpot.spot_code : null
//         }

//         this.spots = spots.map(spot => {
//           const car = this.cars.find(c => c.spot_id === spot.id)
//           return {
//             ...spot,
//             car: car || null,
//             // robot_present: !!spot.robot,
//             robot_present: this.robotSpotCode === spot.spot_code,
//           }
//         })

//         console.log('[fetchSpots] 주차면 정보 로드 성공 (ENTRY/EXIT 포함)')
//       } catch (err) {
//         console.error('[fetchSpots] 주차면 정보 로드 실패:', err)
//       }
//     },


//     // 로그 가져오기
//     async fetchLogs() {
//       try {
//         const res = await axios.get(`${API_BASE_URL}/parking/api/logs`)
//         this.logs = Array.isArray(res.data) ? res.data : []
//         console.log('[fetchLogs] 입출차 로그 로드 성공')
//       } catch (err) {
//         console.error('[fetchLogs] 입출차 로그 로드 실패:', err)
//       }
//     },

//     // 로그 추가 (최대 10개 유지)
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

//     startMovingCar({ car_number, target }) {
//       this.movingCar = { car_number }
//       this.movingTarget = target || null
//     },
//     finishMovingCar() {
//       this.movingCar = null
//       this.movingTarget = null
//     },
//   },
// })