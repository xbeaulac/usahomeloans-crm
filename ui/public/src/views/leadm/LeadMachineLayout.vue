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
    class="grid grid-rows-[4rem_1fr] h-screen"
    :class="sidebarExpanded ? 'grid-cols-[16rem_1fr]' : 'grid-cols-[4.5rem_1fr]'"
  >
    <Window
      v-for="win in winStore.windows"
      :id="win.id"
      :key="win.id"
      :args="win.args"
      :content="win.content"
      :title="win.title"
    />

    <vue-final-modal
      v-if="newLeadModal"
      v-model="newLeadModal.show"
      classes="modal-container"
      click-to-close
      content-class="modal-content"
      esc-to-close
    >
      <LeadNew />
    </vue-final-modal>
    <Navbar class="navbar" />
    <Sidebar class="sidebar scrollbar-none" />
    <div class="scrollbar-none px-8 py-6">
      <router-view />
    </div>
  </div>
</template>

<script lang="ts" setup>
import { IModal, useModalStore } from '@/stores/modal';
import { useSocketStore } from '@/stores/websocket';
import { useWindowStore } from '@/stores/windowManager';
import { onMounted } from 'vue';
import { storeToRefs } from 'pinia';
import { RouterView } from 'vue-router';
import Loader from '@/components/Loader.vue';
import { useAuthStore } from '@/stores/auth';

import Window from '@/components/Window.vue';
import LeadNew from '@/views/LeadNew.vue';
import Navbar from '@/views/leadm/NavBar.vue';
import Sidebar from '@/components/Sidebar.vue';
import { useLeadStore } from '@/stores/leadStore';
import { useUIStore } from '@/stores/gds/uiStore';

const authStore = useAuthStore();
const winStore = useWindowStore();
const uiStore = useUIStore();
const {sidebarExpanded} = storeToRefs(uiStore);

const modalStore = useModalStore();
const {addModal} = modalStore;
const newLeadModal: IModal = addModal('newLead');

const {httpPendingRequests, isLoading} = storeToRefs(authStore);

onMounted(async () => {
  console.log('LeadMachineLayout mounted');
  const leadStore = useLeadStore();
  leadStore.watchLeadAuth();

  const sockStore = useSocketStore();
  await sockStore.watchAuth();
});
</script>

<style lang="scss" scoped>

.navbar {
  grid-column: 1 / -1;
  grid-row: 1 / 2;
}

.sidebar {
  grid-column: 1 / 2;
  grid-row: 2 / 3;
}

.scrollbar-none {
  overflow: scroll;
  scrollbar-width: none;
}

.scrollbar-none::-webkit-scrollbar {
  display: none; /* Safari and Chrome */
}

::v-deep(.modal-container) {
  display: flex;
  align-items: center;
  justify-content: center;
}

::v-deep(.modal-content) {
  width: 50vw;
  border-radius: var(--radius);
}
</style>
