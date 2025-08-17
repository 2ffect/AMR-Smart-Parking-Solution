// src/stores/parkingStore.js
import { defineStore } from 'pinia'
import axios from 'axios'

const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'
// const API_BASE_URL = 'http://localhost:8000'

// 공용 axios 인스턴스 (네트워크 튼튼하게)
const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: false,
  timeout: 8000,
  headers: { 'Content-Type': 'application/json' },
})

export const useParkingStore = defineStore('parking', {
  state: () => ({
    cars: [],
    spots: [],
    logs: [],
    selectedCar: null,

    // 로봇 위치(코드)
    robotSpotCode: null,
    // 로봇 위치 최신화 메타(레이스 방지용)
    lastRobotUpdateMs: 0,
    lastRobotSource: 'db', // 'socket' | 'db'

    // UI용 이동 상태
    movingCar: null,
    movingTarget: null,

    // 폴링 핸들러
    _robotPoller: null,

    // carry 상태별 렌더링 제어
    carryMode: null, 
    carryHasCar: false,   // 실제로 pick 하고 있는지 (렌더링용)
    carryPickupCode: null // 픽업코드 (렌더링 예외용)
  }),

  actions: {
    // ─────────────────────────────────────────────
    // 헬퍼
    // ─────────────────────────────────────────────
    normalizeCar(raw) {
      if (!raw || typeof raw !== 'object') return null

      const created_at = raw.created_at ?? raw.createdAt ?? null
      let entry_date = ''
      let entry_hhmm = ''

      if (typeof created_at === 'string' && created_at) {
        const [d, tRaw] = created_at.split(/[ T]/) // ' ' 또는 'T'
        entry_date = d || ''
        entry_hhmm = (tRaw || '').slice(0, 5)
      }

      if (!entry_hhmm) {
        const t = raw.entry_time ?? raw.entryTime ?? ''
        entry_hhmm = (typeof t === 'string' && t.includes(':')) ? t.slice(0, 5) : ''
      }

      const spot_id =
        raw.spot_id != null ? Number(raw.spot_id)
        : raw.spot != null ? Number(raw.spot)
        : raw.current_spot_id != null ? Number(raw.current_spot_id)
        : null

      return {
        ...raw,
        created_at,
        entry_date,
        entry_hhmm,
        entry_time: raw.entry_time ?? raw.entryTime ?? entry_hhmm,
        spot_id,
      }
    },

    // spots 배열에서 robot flag를 읽어 화면 상태에 반영(조건부 덮어쓰기)
    updateRobotFromSpots() {
      if (!Array.isArray(this.spots)) return
      // 백엔드 robot -> 프런트 보조 플래그 복사
      this.spots = this.spots.map(s => ({ ...s, robot_present: !!s.robot }))
      const hit = this.spots.find(s => s?.robot)
      // 이동 중에는 소켓 값 유지(덮어쓰지 않음)
      if (this.movingCar) return
      // 방금(예: 800ms 이내) 소켓으로 갱신된 경우도 유지
      if (this.lastRobotSource === 'socket' && Date.now() - this.lastRobotUpdateMs < 800) return
      this.robotSpotCode = hit ? hit.spot_code : null      
    },

    // 화면에서 로봇 위치를 강제 설정(소켓 이벤트 등 즉시 반응용)
    setRobotByCode(code) {
      this.robotSpotCode = code || null
      this.lastRobotSource = 'socket'
      this.lastRobotUpdateMs = Date.now()
      if (Array.isArray(this.spots) && this.spots.length) {
        this.spots = this.spots.map(s => ({
          ...s,
          robot: s.spot_code === this.robotSpotCode,         // 내부 플래그도 맞춰주기
          robot_present: s.spot_code === this.robotSpotCode,
        }))
      }
    },

    // spots에 현재 cars 정보를 합쳐서 붙이기
    rebindCarsIntoSpots() {
      if (!Array.isArray(this.spots)) return
      const map = new Map(this.cars.map(c => [c.spot_id, c]))
      this.spots = this.spots.map(s => ({
        ...s,
        car: map.get(s.id) || null,
        robot_present: s.robot_present ?? !!s.robot,
      }))
    },

    // ─────────────────────────────────────────────
    // API
    // ─────────────────────────────────────────────
    async fetchCars() {
      try {
        const { data } = await api.get('/parking/api/cars')
        const raw = Array.isArray(data) ? data : []
        this.cars = raw.map(this.normalizeCar)
        // 차량이 바뀌었을 수 있으니 spots에 다시 바인딩
        this.rebindCarsIntoSpots()
        // 안전망: 로봇위치도 spots 기준으로 보정
        this.updateRobotFromSpots()
        console.log('[fetchCars] 차량 정보 로드 성공')
      } catch (err) {
        console.error('[fetchCars] 차량 정보 로드 실패:', err)
      }
    },

    async fetchSpots() {
      try {
        const { data } = await api.get('/parking/api/spots')
        this.spots = Array.isArray(data) ? data : []
        // DB는 커밋 이벤트 후 정합성 맞추기에만 사용.
        // 로봇 위치는 조건부로만 덮어쓰도록 updateRobotFromSpots에서 제어
        this.updateRobotFromSpots()
        // 차량 정보 다시 연결
        this.rebindCarsIntoSpots()
        console.log('[fetchSpots] 주차면 정보 로드 성공 (ENTRY/EXIT 포함)')
      } catch (err) {
        console.error('[fetchSpots] 주차면 정보 로드 실패:', err)
      }
    },

    async fetchLogs() {
      try {
        const { data } = await api.get('/parking/api/logs')
        this.logs = Array.isArray(data) ? data : []
        // 로그 주기 갱신 시에도 로봇 위치 보정(안전망)
        this.updateRobotFromSpots()
        console.log('[fetchLogs] 입출차 로그 로드 성공')
      } catch (err) {
        console.error('[fetchLogs] 입출차 로그 로드 실패:', err)
      }
    },

    // 가벼운 로봇 폴링(엔드포인트 분리 없으면 spots 재사용)
    async fetchRobot() {
      try {
        const { data } = await api.get('/parking/api/spots')
        const spots = Array.isArray(data) ? data : []
        const hit = spots.find(s => s?.robot)
        this.setRobotByCode(hit ? hit.spot_code : null)
      } catch (err) {
        console.error('[fetchRobot] 로봇 위치 갱신 실패:', err)
      }
    },

    // ─────────────────────────────────────────────
    // 폴링
    // ─────────────────────────────────────────────
    // startRobotPolling(intervalMs = 1500) {
    //   if (this._robotPoller) return
    //   this._robotPoller = setInterval(async () => {
    //     try {
    //       // 이동 중에는 소켓이 진실원천 → DB로 덮어쓰지 않음
    //       if (this.movingCar) return
    //       await this.fetchSpots()
    //     } catch (e) {
    //       console.warn('[poll] fetchSpots fail:', e?.message || e)
    //     }
    //   }, intervalMs)
    // },
    // stopRobotPolling() {
    //   if (!this._robotPoller) return
    //   clearInterval(this._robotPoller)
    //   this._robotPoller = null
    // },

    // ─────────────────────────────────────────────
    // 기타 유틸
    // ─────────────────────────────────────────────
    clearRobotPresence() {
      this.spots = this.spots.map(s => ({ ...s, robot_present: false, robot: false }))
      this.robotSpotCode = null
    },

    appendLog(message) {
      this.logs.unshift(message)
      if (this.logs.length > 10) this.logs = this.logs.slice(0, 10)
    },

    selectCar(car) {
      this.selectedCar = car
    },

    startMovingCar({ car_number, target, mode = null, pickup_code = null }) {
      this.movingCar = { car_number }
      this.movingTarget = target || null
      this.carryMode = mode
      // ✅ move 조건에 맞춰 exit도 동일: 시작부터 '든 상태'로 렌더링
      this.carryHasCar = true
      // ✅ move와 동일하게 pickup_code는 미사용(렌더링 예외 제거)
      this.carryPickupCode = null
      // 이동 시작 시점엔 폴링을 잠시 정지(소켓 우선)
      this.stopRobotPolling?.()
    },
    finishMovingCar() {
      this.movingCar = null
      this.movingTarget = null
      this.carryMode = null
      this.carryHasCar = false
      this.carryPickupCode = null
      // 이동 종료 후 폴링 재개
      this.startRobotPolling?.()
    },
    setCarryHasCar(v) { this.carryHasCar = !!v 
    },
  },
})

