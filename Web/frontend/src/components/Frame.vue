<!-- src/components/Frame.vue -->
<template>
  <div class="app-container">
    <header class="app-header">
      <h1>이공칠모빌리티 오토파커 관리 시스템</h1>
    </header>

    <div class="layout">
      <AsideSubsection />
      <MainSubsection />
    </div>
  </div>
</template>

<script>
import AsideSubsection from './AsideSubsection.vue';
import MainSubsection from './MainSubsection.vue';

export default {
  name: 'Frame',
  components: {
    AsideSubsection,
    MainSubsection
  }
}

</script>

<style scoped>
.app-container {
  max-width: 1200px;  /* ✅ 가운데로 모으기 */
  margin: 24px auto;
  padding: 0 16px;
}

.app-header {
  margin-bottom: 16px;
}
.app-header h1 {
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -.2px;
}

.layout {
  display: grid;
  grid-template-columns: 280px 1fr; 
  gap: 20px;
}

@media (max-width: 980px) {
  .layout {
    grid-template-columns: 1fr;
  }
}
</style>
