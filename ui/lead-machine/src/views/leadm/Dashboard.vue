<template>
  <div class="flex flex-col gap-6">
    <div class="flex justify-between items-center h-fit">
      <h2 class="text-3xl font-medium">Welcome back, John.</h2>
      <div class="flex gap-3 items-center">
        <button class="btn btn-secondary font-normal">
          <span class="material-icons">calendar_today</span>
          Today
        </button>
        <p class="text-ui-700">compared to</p>
        <XSelect
          v-model="date"
          :options="dates"
          class="select select-md text-ui-900 w-fit"
        />
        <button class="btn btn-secondary btn-square">
          <span class="material-icons">settings</span>
        </button>
      </div>
    </div>
    <div class="grid grid-cols-3 gap-x-6">
      <div
        class="flex flex-col bg-ui-200/50 border border-ui-300 border-solid rounded-lg p-6"
      >
        <p class="text-base">
          Loans closed by
          <XSelect
            v-model="scale"
            class="select select-borderless select-md w-fit"
            :options="scales"
          />
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import XSelect from '@/components/gds2/XSelect.vue';
import {ref} from 'vue';

const scales = ref(['state', 'city']);
const scale = ref(scales.value[0]);
const dates = ref(['Yesterday', 'Last Week', 'Last Month', 'Last Year', 'Custom']);
const date = ref(dates.value[0]);
</script>
