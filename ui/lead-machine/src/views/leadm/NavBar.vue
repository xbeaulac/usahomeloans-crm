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

const isOpen = ref(false);
</script>

<template>
  <nav
    class="sticky w-full z-10 grid grid-cols-[1fr_auto_auto] gap-3 items-center border-b border-solid border-ui-300 bg-ui-100 h-16 col-start-2 col-end-3 row-start-1 row-end-2"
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
    <button class="btn btn-borderless ml-auto" @click="isOpen = true">
      Create
      <span class="material-icons text-white">add</span>
    </button>
    <!--    </router-link>-->
    <div class="flex items-center gap-1 mr-8 justify-self-end">
      <XAvatar />
    </div>
  </nav>
  <XModal v-model="isOpen" title="Add Lead" class="w-3/4 bg-red-500">
    <div class="grid grid-cols-[1fr_auto_1fr] gap-8">
      <form class="grid grid-cols-6 gap-4">
        <div class="form-input col-span-3 mb-4">
          <label for="new-lead-first-name" class="form-label">First
            Name</label>
          <input id="new-lead-first-name" type="text" class="input">
        </div>
        <div class="form-input col-span-3 mb-4">
          <label for="new-lead-last-name" class="form-label">Last
            Name</label>
          <input id="new-lead-last-name" type="text" class="input">
        </div>
        <div class="form-input col-span-full">
          <label for="new-lead-street-address" class="form-label">Street
            Address</label>
          <input id="new-lead-street-address" type="text" class="input">
        </div>
        <div class="form-input col-span-2">
          <label for="new-lead-apt-number" class="form-label">Apt.
            Number</label>
          <input id="new-lead-apt-number" type="text" class="input">
        </div>
        <div class="form-input col-span-2">
          <label for="new-lead-zip-code" class="form-label">Zip Code</label>
          <input id="new-lead-zip-code" type="text" class="input">
        </div>
        <div class="form-input col-span-2">
          <label for="new-lead-state" class="form-label">State</label>
          <input id="new-lead-state" type="text" class="input">
        </div>
        <div class="form-input col-span-full mt-4">
          <label for="new-lead-lien-amount" class="form-label">Lien
            Amount</label>
          <input id="new-lead-lien-amount" type="text" class="input">
        </div>
      </form>
      <div
        class="grid grid-rows-[1fr_auto_1fr] grid-cols-1 justify-items-center gap-4"
      >
        <div class="w-px h-auto border-l-2 border-solid border-ui-300" />
        <p class="text-base text-ui-700">Or</p>
        <div class="w-px h-auto border-l-2 border-solid border-ui-300" />
      </div>
      <label
        class="flex flex-col items-center justify-center rounded-lg border-2 border-dashed border-ui-300 bg-ui-200 hover:bg-ui-100 hover:cursor-pointer transition"
        for="new-lead-upload-file"
      >
        <span class="material-icons text-4xl text-ui-700 mb-4">file_upload</span>
        <span class="text-base text-ui-800 leading-none mb-2">
          <span class="font-medium">Click to upload</span> or drag and
          drop
        </span>
        <span class="text-ui-700 text-sm">
          CSV or TXT
        </span>
        <input id="new-lead-upload-file" type="file" class="hidden">
      </label>
    </div>
    <div class="flex mt-6">
      <button class="btn btn-primary ml-auto">Add Lead</button>
    </div>
  </XModal>
</template>
