<template>
  <span
    class="w-fit h-fit py-1 px-2 rounded-full inline-flex items-center justify-center"
    :class="bgColor"
  >
    <p class="text-xs font-semibold leading-none uppercase text-white translate-y-[0.5px]">
      <slot />
    </p>
  </span>
</template>

<script lang="ts" setup>
defineProps({
  bgColor: {type: String, required: true}
})
</script>
