<template>
  <section class="status">
    <h2 class="header">
      Status
    </h2>
    <div class="status-columns">
      <StatusColumn
        v-for="n in 6"
        :key="n"
      />
    </div>
  </section>
</template>

<script setup lang="ts">
import StatusColumn from '@/components/templates/StatusColumn.vue';
</script>

<style scoped lang="scss">
@use "@/assets/css/global" as g;

.status {
  overflow-x: scroll;
}

.status-columns {
  width: max-content;
  display: flex;
  gap: g.$s4;
}
</style>
