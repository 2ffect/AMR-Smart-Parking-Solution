// src/stores/LogStore.js
import { defineStore } from 'pinia'

export const useLogStore = defineStore('execPlan', {
  state: () => ({
    steps: [],           // [{ description, car, from, to, grid? }, ...]
    currentStep: -1,     // -1 means not started
  }),
  getters: {
    totalSteps: (s) => s.steps.length,
    hasSteps: (s) => s.steps.length > 0,
    isCompleted: (s) => s.steps.length > 0 && s.currentStep >= s.steps.length - 1,
  },
  actions: {
    setPlan(steps) {
      this.steps = Array.isArray(steps) ? steps : []
      this.currentStep = this.steps.length > 0 ? 0 : -1
    },
    clearPlan() {
      this.steps = []
      this.currentStep = -1
    },
    setCurrentStep(index) {
      if (!Array.isArray(this.steps) || this.steps.length === 0) {
        this.currentStep = -1
        return
      }
      const clamped = Math.max(0, Math.min(index, this.steps.length - 1))
      this.currentStep = clamped
    },
    stepForward() {
      if (this.steps.length === 0) return
      if (this.currentStep < this.steps.length - 1) {
        this.currentStep += 1
      }
    },
  },
})


