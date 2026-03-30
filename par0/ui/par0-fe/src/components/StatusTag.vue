<template>
  <span
    class="badge bg-opacity-75 border-opacity-75 dark:bg-opacity-25 dark:border-opacity-25"
    :class="bgColor"
  >
    <slot />
  </span>
</template>

<script lang="ts" setup>
defineProps({
  bgColor: {type: String, required: true}
});
</script>
