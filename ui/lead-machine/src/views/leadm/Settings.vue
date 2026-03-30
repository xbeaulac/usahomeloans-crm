<template>
  <div class="flex flex-col">
    <div class="form-toggle">
      <XToggle :checked="theme === 'dark'" @click="toggleTheme" />
      <label class="form-label">Dark Theme</label>
    </div>
    <p class="text-sm text-ui-700">
      Version {{ appVersion }}
    </p>
  </div>
</template>

<script setup lang="ts">
import XToggle from '@/components/gds2/XToggle.vue';
import {useUIStore} from '@/stores/gds/uiStore';
import {storeToRefs} from 'pinia';

const uiStore = useUIStore();
const {toggleTheme} = uiStore;
const {theme} = storeToRefs(uiStore);

const appVersion = import.meta.env.VITE_APP_VERSION;
</script>
