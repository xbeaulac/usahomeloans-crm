<template>
  <div class="grid grid-cols-[16rem_1fr]">
    <Filter v-if="showFilter" />
    <div
      class="flex flex-col gap-6"
      :class="showFilter ? undefined : 'col-span-full'"
    >
      <div class="flex justify-between items-center">
        <div class="flex gap-1 items-center">
          <button
            class="btn btn-borderless btn-square mr-2"
            @click="showFilter = !showFilter"
          >
            <span class="material-icons">{{ showFilter ? 'arrow_back_ios' : 'sort' }}</span>
          </button>
          <h2 class="text-3xl font-medium">All Leads</h2>
        </div>
        <div class="form-toggle">
          <XToggle @click="toggleLeadDisplay" />
          <label class="form-label">List</label>
        </div>
      </div>
      <LeadGrid :type="leadDisplay" />
    </div>
  </div>
</template>

<script setup lang="ts">
import LeadGrid from '@/components/LeadGrid.vue';
import Filter from '@/components/Filter.vue';
import XToggle from '@/components/gds2/XToggle.vue';
import {Ref, ref} from 'vue';
import XSegmentedControl from '@/components/gds2/XSegmentedControl.vue';

const showFilter = ref(false);
const leadDisplay: Ref<'card' | 'list-item'> = ref('list-item');

const toggleLeadDisplay = () => {
  leadDisplay.value = leadDisplay.value === 'card' ? 'list-item' : 'card';
};
</script>
