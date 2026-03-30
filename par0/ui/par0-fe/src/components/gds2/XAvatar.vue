<template>
  <div
    class="relative h-10 w-10 flex justify-center items-center bg-primary-100 text-primary-500 border border-solid border-primary-200 rounded-full"
  >
    {{ initials }}
    <div
      class="absolute h-3 w-3 border-2 border-solid border-ui-100 rounded-full bg-green-500 -bottom-px -right-px"
    />
  </div>
</template>

<script setup lang="ts">
import {useAuthStore} from '@/stores/auth';
import {computed} from 'vue';

const auth = useAuthStore();
const initials = computed(() => {
  return `${auth.user?.given_name?.[0].toUpperCase()}${auth.user?.family_name?.[0].toUpperCase()}`;
});
</script>

<style scoped>

</style>
