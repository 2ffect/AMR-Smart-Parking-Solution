<!-- src/components/ClockBox.vue -->
<template>
  <div class="card clock-card">
    <div class="clock-title"></div>
    <div class="clock-date">{{ dateLine }}</div>
    <div class="clock-time">{{ timeLine }}</div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const dateLine = ref('')
const timeLine = ref('')
let t = null

function tick() {
  const now = new Date()

  // @@@@년 @@월 @@일 @요일
  const df = new Intl.DateTimeFormat('ko-KR', {
    year: 'numeric', month: '2-digit', day: '2-digit', weekday: 'long',
    timeZone: 'Asia/Seoul',
  })
  const parts = df.formatToParts(now).reduce((a, p) => (a[p.type]=p.value, a), {})
  dateLine.value = `${parts.year}년 ${parts.month}월 ${parts.day}일 ${parts.weekday}`

  // @@ : @@ : @@ (24시간제)
  const tf = new Intl.DateTimeFormat('ko-KR', {
    hour: '2-digit', minute: '2-digit', second: '2-digit',
    hour12: false, timeZone: 'Asia/Seoul',
  })
  timeLine.value = tf.format(now)
}

onMounted(() => {
  tick()
  // 초 경계에 맞춰 1초 갱신
  const delay = 1000 - (Date.now() % 1000)
  t = setTimeout(function loop() {
    tick()
    t = setTimeout(loop, 1000)
  }, delay)
})
onUnmounted(() => t && clearTimeout(t))
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700&display=swap');

.card { 
  background: var(--surface);
  border:1px solid var(--border);
  border-radius: var(--radius);
  padding:16px;
  text-align:center;
  box-shadow: var(--shadow-sm);
}

.clock-title { font-weight:700; font-size:15px; color: var(--text); }

/* 날짜 */
.clock-date { 
  font-weight:600; 
  color: var(--muted); 
  margin-bottom:6px;
}

/* 시간: 전자시계 폰트 */
.clock-time { 
  font-family: 'Orbitron', ui-monospace, monospace;
  font-variant-numeric: tabular-nums;
  font-size:32px; 
  font-weight:700; 
  letter-spacing:2px; 
  color: var(--text);
}

@media (max-width: 980px) {
  .clock-time { font-size:28px; }
}
</style>
