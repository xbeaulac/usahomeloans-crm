<script lang="ts" setup>
import XModal from '@/components/gds2/XModal.vue';
import ChatWindow from '@/components/ChatWindow.vue';
import {type IWindow, useWindowStore} from '@/stores/windowManager';
import {ref} from 'vue';
import XAvatar from '@/components/gds2/XAvatar.vue';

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
  <nav
    class="sticky w-full z-10 grid grid-cols-[1fr_auto] items-center border-b border-solid border-ui-300 bg-ui-100 h-16 col-start-2 col-end-3 row-start-1 row-end-2"
  >
    <!--    <router-link-->
    <!--      :to="{name: 'Leads'}" class="w-5/6 px-8 justify-self-start"-->
    <!--      draggable="false"-->
    <!--      tabindex="-1"-->
    <!--    >-->
    <input
      type="text"
      class="w-5/6 px-8 justify-self-start input bg-inherit border-0 indent-0 focus-visible:shadow-none"
      placeholder="Search..."
    >
    <!--    </router-link>-->
    <div class="flex items-center gap-1 mr-8 justify-self-end">
      <XAvatar />
    </div>
  </nav>
</template>
