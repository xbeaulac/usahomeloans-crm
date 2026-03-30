<template>
  <div class="code-snippet">
    <span class="title">{{ title }}</span>
    <pre>{{ code }}</pre>
  </div>
</template>

<script setup lang="ts">
defineProps({
  code: { type: String, default: "" },
  title: { type: String, default: "" },
});
</script>
<style scoped></style>
