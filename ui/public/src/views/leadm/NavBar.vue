<script lang="ts" setup>
import ChatWindow from '@/components/ChatWindow.vue';
import { useModalStore } from '@/stores/modal';
import { type IWindow, useWindowStore } from '@/stores/windowManager';
import AuthenticationButton
  from '@/components/buttons/AuthenticationButton.vue';
import { useUIStore } from '@/stores/gds/uiStore';
import { storeToRefs } from 'pinia';

const modalStore = useModalStore();
const {showModal} = modalStore;

const uiStore = useUIStore();
const {sidebarExpanded} = storeToRefs(uiStore);

const handleCLick = () => {
  console.log('modal opening');
  showModal('newLead');
}

const winStore = useWindowStore();
let chatWin: IWindow;

const openChat = () => {
  if (!chatWin || (chatWin && !winStore.getWindow(chatWin.id))) {
    chatWin = winStore.openWindow(
      'All Users',
      ChatWindow,
      ['minimize', 'close'],
      {channelId: '*'}
    );
  }
};
</script>

<template>
  <nav class="sticky h-16 w-screen z-20 grid grid-cols-[4.5rem_auto_1fr_auto] items-center border-b border-solid border-ui-300">
    <button class="btn btn-lg ml-px justify-self-center" @click="sidebarExpanded = !sidebarExpanded">
      <span class="material-icons text-ui-900">menu</span>
    </button>
    <router-link :to="{ name: 'LMHome' }" class="flex items-center w-fit gap-1" tabindex="-1">
      <img class="h-6 w-6 -translate-y-px" alt="USA Home Loans Logo" src="@/assets/logo.webp">
      <h1 class="font-serif text-xl tracking-tight">Lead Machine</h1>
    </router-link>
    <router-link
      :to="{name: 'Leads'}" class="w-5/6 px-8 justify-self-center" draggable="false"
      tabindex="-1"
    >
      <input type="text" class="input bg-ui-200" placeholder="Search">
    </router-link>
    <div class="flex items-center gap-1 mr-8 justify-self-end">
      <button class="btn btn-borderless btn-square" @click="handleCLick">
        <span class="material-icons">add</span>
      </button>
      <button class="btn btn-borderless btn-square" @click.stop="openChat">
        <span class="material-icons">chat</span>
      </button>

      <AuthenticationButton />
    </div>
  </nav>
</template>
