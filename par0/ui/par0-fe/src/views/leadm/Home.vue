<template>
  <div class="flex flex-col gap-6">
    <div class="flex items-center gap-3">
      <h2 class="text-3xl font-medium">Leads</h2>
      <button class="btn btn-primary btn-square ml-auto" @click="isOpen = true">
        <span class="material-icons text-white">add</span>
      </button>
      <div class="w-10">
        <XPopover position="bottom" offset="2" class="shadow-xl">
          <XPopoverButton class="btn btn-secondary btn-square shadow-none">
            <span class="material-icons">filter_list</span>
          </XPopoverButton>
          <template #content>
            <Filter />
          </template>
        </XPopover>
      </div>
      <XSegmentedControl
        v-slot="{segment}" v-model="leadDisplay"
        name="lead-display-mode"
        :segments="Object.keys(leadDisplaySegments)"
      >
        <label :for="segment" class="flex justify-center items-center">
          <span class="material-icons">{{
            leadDisplaySegments[segment]
          }}</span>
        </label>
      </XSegmentedControl>
    </div>
    <LeadGrid :type="leadDisplay" />
  </div>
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

<script setup lang="ts">
import LeadGrid from '@/components/LeadGrid.vue';
import {Ref, ref} from 'vue';
import XSegmentedControl from '@/components/gds2/XSegmentedControl.vue';
import XModal from '@/components/gds2/XModal.vue';
import XPopover from '@/components/gds2/XPopover.vue';
import XPopoverButton from '@/components/gds2/XPopoverButton.vue';
import Filter from '@/components/Filter.vue';

const leadDisplaySegments = ref({card: 'apps', 'list-item': 'view_headline'});
const leadDisplay: Ref<'card' | 'list-item'> = ref('list-item');
const isOpen = ref(false);
</script>
