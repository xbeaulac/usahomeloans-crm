<template>
  <div class="flex flex-col">
    <div class="form-toggle">
      <XToggle @click="toggleTheme" />
      <label class="form-label">Dark Theme</label>
    </div>
    <p class="text-sm text-ui-700">
      Version {{ appVersion }}
    </p>
  </div>
</template>

<script setup lang="ts">
import XToggle from '@/components/gds2/XToggle.vue';
import { useUIStore } from '@/stores/gds/uiStore';
const uiStore = useUIStore();
const { toggleTheme } = uiStore;

const appVersion = import.meta.env.VITE_APP_VERSION;
</script>
