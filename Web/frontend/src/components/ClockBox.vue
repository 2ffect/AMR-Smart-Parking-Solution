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
/* Google Fonts 전자시계 폰트 불러오기 */
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700&display=swap');

/* 카드 톤은 Aside와 동일 */
.card { 
  background:#fff; 
  border:1px solid #e9ecef; 
  border-radius:12px; 
  padding:16px;
  text-align: center; /* ✅ 가운데 정렬 */
}

/* 헤더: 가운데 정렬 */
.clock-head {
  display:flex; 
  flex-direction: column; 
  align-items:center; 
  gap:4px; 
  margin-bottom:8px;
}
.clock-title { font-weight:700; font-size:15px; color:#212529; }
.clock-sub { font-size:12px; color:#adb5bd; }

/* 날짜: 중앙정렬 */
.clock-date { 
  font-weight:600; 
  color:#495057; 
  margin-bottom:6px;
}

/* 시간: 전자시계 폰트 + 크기 확대 */
.mono { 
  font-family: 'Orbitron', ui-monospace, monospace; /* ✅ 전자시계 느낌 */
  font-variant-numeric: tabular-nums;
}
.clock-time { 
  font-size:28px; 
  font-weight:700; 
  letter-spacing:2px; 
  color:#212529;
}

/* 반응형에서 과도하게 커지지 않도록 */
@media (max-width: 980px) {
  .clock-time { font-size:24px; }
}
</style>