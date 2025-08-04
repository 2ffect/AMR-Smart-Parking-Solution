<!-- Frame -->
<template>
  <div class="frame">
    <div class="body">
      <div class="layout">
        <AsideSubsection />
        <MainSubsection />
      </div>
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
}
</style>
