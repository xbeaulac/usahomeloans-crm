<template>
  <button @click="login">
    Log In
  </button>
</template>

<script lang="ts" setup>
import {useAuthStore} from '@/stores/auth';

const store = useAuthStore();
const login = () => store.login();
</script>
