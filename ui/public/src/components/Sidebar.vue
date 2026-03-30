<template>
  <div class="flex flex-col items-start justify-between p-3 h-[calc(100vh - 6.4rem)] sticky overflow-y-scroll border-r border-ui-300">
    <div class="flex flex-col items-start gap-1 w-full">
      <router-link :to="{ name: 'Dashboard' }" class="btn btn-sidebar" :class="sidebarExpanded ? 'justify-start' : 'justify-normal'">
        <span class="material-icons text-ui-800">home</span>
        {{ sidebarExpanded ? 'Home' : undefined }}
      </router-link>
      <router-link :to="{ name: 'LMHome' }" class="btn btn-sidebar" :class="sidebarExpanded ? 'justify-start' : 'justify-normal'">
        <span class="material-icons text-ui-800">people</span>
        {{ sidebarExpanded ? 'My Leads' : undefined }}
      </router-link>
      <router-link :to="{ name: 'Leads' }" class="btn btn-sidebar" :class="sidebarExpanded ? 'justify-start' : 'justify-normal'">
        <span class="material-icons text-ui-800">contacts</span>
        {{ sidebarExpanded ? 'All Leads' : undefined }}
      </router-link>
      <router-link :to="{ name: 'About' }" class="btn btn-sidebar" :class="sidebarExpanded ? 'justify-start' : 'justify-normal'">
        <span class="material-icons text-ui-800">person</span>
        {{ sidebarExpanded ? 'About' : undefined }}
      </router-link>
    </div>
    <div class="flex flex-col w-full items-start gap-0.5">
      <router-link :to="{ name: 'Settings' }" class="btn btn-sidebar" :class="sidebarExpanded ? 'justify-start' : 'justify-normal'">
        <span class="material-icons text-ui-800">settings</span>
        {{ sidebarExpanded ? 'Settings' : undefined }}
      </router-link>
      <button class="btn btn-sidebar" :class="sidebarExpanded ? 'justify-start' : 'justify-normal'" @click="logout">
        <span class="material-icons text-ui-800">power_settings_new</span>
        {{ sidebarExpanded ? 'Log Out' : undefined }}
      </button>
    </div>
  </div>
</template>

<script lang="ts" setup>
import {useAuthStore} from '@/stores/auth';
import {useUIStore} from '@/stores/gds/uiStore';
import {storeToRefs} from 'pinia';
const uiStore = useUIStore();
const {sidebarExpanded} = storeToRefs(uiStore);

const authStore = useAuthStore();
const {logout} = authStore;
</script>

<style scoped lang="postcss">
.btn-sidebar {
  @apply font-normal text-ui-800 w-full border border-transparent hover:border-ui-300;
  scrollbar-width: none;
}
.btn-sidebar.router-link-exact-active span {
  @apply text-primary-500;
}
</style>
