<template>
  <div
    class="flex flex-col items-start justify-between p-3 pt-0 z-[11] fixed h-screen overflow-y-scroll scrollbar-none bg-ui-200 border-r border-ui-300 col-start-1 col-end-2 row-start-1 row-end-3 transition-[width]"
    :class="sidebarExpanded ? 'w-64' : 'w-18'"
  >
    <div class="flex flex-col items-start gap-1 w-full">
      <router-link

        :to="{ name: 'LMHome' }"
        class="flex items-center gap-1.5 justify-start mx-2.5 w-full h-16 mt-1 transition-none"
        tabindex="-1"
      >
        <img
          class="h-7 w-7 min-w-7 -translate-y-px"
          alt="USA Home Loans Logo"
          src="@/assets/logo.webp"
        >
        <h1
          v-if="sidebarExpanded"
          class="font-serif text-lg tracking-normal leading-4"
        >
          Lead<br>Machine
        </h1>
      </router-link>
      <router-link
        :to="{ name: 'Dashboard' }" class="btn btn-sidebar mt-1"
        :class="sidebarExpanded ? 'justify-start' : 'justify-normal'"
      >
        <span class="material-icons text-ui-800">dashboard</span>
        {{ sidebarExpanded ? 'Dashboard' : undefined }}
      </router-link>
      <router-link
        :to="{ name: 'LMHome' }" class="btn btn-sidebar"
        :class="sidebarExpanded ? 'justify-start' : 'justify-normal'"
      >
        <span class="material-icons text-ui-800">people</span>
        {{ sidebarExpanded ? 'Leads' : undefined }}
      </router-link>
      <router-link
        :to="{ name: 'Tasks' }" class="btn btn-sidebar"
        :class="sidebarExpanded ? 'justify-start' : 'justify-normal'"
      >
        <span class="material-icons text-ui-800">checklist</span>
        {{ sidebarExpanded ? 'Tasks' : undefined }}
      </router-link>
      <router-link
        :to="{ name: 'Chat' }" class="btn btn-sidebar"
        :class="sidebarExpanded ? 'justify-start' : 'justify-normal'"
      >
        <span class="material-icons text-ui-800">chat</span>
        {{ sidebarExpanded ? 'Chat' : undefined }}
      </router-link>
    </div>
    <div class="flex flex-col w-full items-start gap-0.5">
      <router-link
        :to="{ name: 'About' }" class="btn btn-sidebar"
        :class="sidebarExpanded ? 'justify-start' : 'justify-normal'"
      >
        <span class="material-icons text-ui-800">code</span>
        {{ sidebarExpanded ? 'Developer' : undefined }}
      </router-link>
      <router-link
        :to="{ name: 'Settings' }" class="btn btn-sidebar"
        :class="sidebarExpanded ? 'justify-start' : 'justify-normal'"
      >
        <span class="material-icons text-ui-800">settings</span>
        {{ sidebarExpanded ? 'Settings' : undefined }}
      </router-link>
      <button
        class="btn btn-sidebar"
        :class="sidebarExpanded ? 'justify-start' : 'justify-normal'"
        @click="logout"
      >
        <span class="material-icons text-ui-800">power_settings_new</span>
        {{ sidebarExpanded ? 'Log Out' : undefined }}
      </button>
    </div>
    <slot />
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
  @apply font-normal text-ui-800 w-full hover:bg-primary-100 whitespace-nowrap;
  scrollbar-width: none;
}

.btn-sidebar.router-link-exact-active {
  @apply bg-primary-100;
}

.btn-sidebar.router-link-exact-active span {
  @apply text-primary-500;
}
</style>
