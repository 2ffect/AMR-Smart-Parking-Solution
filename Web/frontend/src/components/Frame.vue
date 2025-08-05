<<<<<<< HEAD
<!-- src/components/Frame.vue -->
<template>
  <div class="app-container">
    <header class="app-header">
      <h1>이공칠모빌리티 오토파커 관리 시스템</h1>
    </header>

    <div class="layout">
      <AsideSubsection />
      <MainSubsection />
=======
<template>
  <div class="frame">
    <div class="body">
      <div class="layout">
        <AsideSubsection />
        <MainSubsection />
      </div>
>>>>>>> a7cc522 (update:폴더수정)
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
<<<<<<< HEAD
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
=======
};
</script>

<style scoped>
.frame {
  display: flex;
  flex-direction: column;
  background-color: #ffffff;
  border-radius: 12px;
  border: 1px solid #dee2e6;
  overflow: hidden;
  height: 100vh;
}

.body {
  display: flex;
  flex: 1;
  background-color: #f8f9fa;
}

.layout {
  display: flex;
  flex-direction: row;
  width: 100%;
  height: 100%;
>>>>>>> a7cc522 (update:폴더수정)
}
</style>
