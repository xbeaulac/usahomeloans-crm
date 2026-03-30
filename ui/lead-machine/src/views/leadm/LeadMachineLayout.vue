<template>
  <Loader
    v-if="isLoading"
    class="main-loader"
    type="arcs"
  />
  <Loader
    v-if="httpPendingRequests > 0"
    class="http-loader"
    type="arcs"
  />
  <section
    v-if="authStore.error"
    class="container"
  >
    <h2>Callback Result {{ authStore.error }}</h2>
  </section>
  <div
    v-else-if="authStore.isAuthenticated"
    :class="sidebarExpanded ? 'grid-cols-[16rem_1fr]' : 'grid-cols-[4.5rem_1fr]'"
    class="relative z-0 grid h-screen grid-rows-[4rem_1fr]"
  >
    <Window
      v-for="win in winStore.windows"
      :id="win.id"
      :key="win.id"
      :args="win.args"
      :content="win.content"
      :title="win.title"
    />

    <Navbar />
    <Sidebar
      @mouseenter="isHoveringSidebar = true"
      @mouseleave="isHoveringSidebar = false"
    />
    <div
      class="scrollbar-none overflow-y-scroll px-8 py-6 bg-ui-100 col-start-2 col-end-3 row-start-2 row-end-3"
    >
      <router-view />
    </div>
    <button
      v-if="isHoveringSidebar"
      :class="sidebarExpanded ? 'left-[16rem]' : 'left-[4.5rem]'"
      class="btn btn-secondary btn-sm btn-circle fixed z-[12] left-[16rem] top-[4rem] -translate-x-1/2 -translate-y-1/2 transition-all"
      @click="toggleSidebar"
      @mouseenter="isHoveringSidebar = true"
      @mouseleave="isHoveringSidebar = false"
    >
      <span class="material-icons"
      >{{ sidebarExpanded ? "chevron_left" : "chevron_right" }}</span>
    </button>
  </div>
</template>

<script lang="ts" setup>
import { useSocketStore } from "@/stores/websocket";
import { useWindowStore } from "@/stores/windowManager";
import { onMounted, ref, watch } from "vue";
import { storeToRefs } from "pinia";
import { RouterView } from "vue-router";
import Loader from "@/components/Loader.vue";
import { useAuthStore } from "@/stores/auth";

import Window from "@/components/Window.vue";
import Navbar from "@/views/leadm/NavBar.vue";
import Sidebar from "@/components/Sidebar.vue";
import { useUserStore } from "@/stores/userStore";
import { useLeadStore } from "@/stores/leadStore";
import { useUIStore } from "@/stores/gds/uiStore";

const authStore = useAuthStore();
const winStore = useWindowStore();
const uiStore = useUIStore();
const { sidebarExpanded } = storeToRefs(uiStore);
import authService from "@/integration/userService";
import { IAjaxResponse } from "@/common/httpService";

const { httpPendingRequests, isLoading } = storeToRefs(authStore);

const isHoveringSidebar = ref(false);

const toggleSidebar = () => {
  sidebarExpanded.value = !sidebarExpanded.value;
  localStorage.sidebarExpanded = sidebarExpanded.value;
};

onMounted(async () => {
  console.log("LeadMachineLayout mounted");

  document.documentElement.classList.add("no-transition"); // Disable transitions
  // init theme
  if (localStorage.theme === "dark" || (!("theme" in localStorage) && window.matchMedia("(prefers-color-scheme: dark)").matches)) {
    document.documentElement.classList.remove("light");
    document.documentElement.classList.add("dark");
    localStorage.theme = "dark";
  } else {
    document.documentElement.classList.remove("dark");
    document.documentElement.classList.add("light");
    localStorage.theme = "light";
  }

  //init sidebar
  if ("sidebarExpanded" in localStorage) {
    sidebarExpanded.value = localStorage.sidebarExpanded === "true";
  } else {
    localStorage.sidebarExpanded = true;
  }

  document.documentElement.offsetHeight; // Trigger a reflow, flushing the CSS changes
  document.documentElement.classList.remove("no-transition"); // Re-enable transitions

  const leadStore = useLeadStore();
  leadStore.leadListLoad();

  const sockStore = useSocketStore();
  sockStore.watchAuth();

  // Load the list of users
  const userStore = useUserStore();
  userStore.userListLoad();
});
</script>
