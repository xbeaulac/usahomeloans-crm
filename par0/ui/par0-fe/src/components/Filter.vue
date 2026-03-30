<template>
  <div class="w-64 h-full pr-8">
    <h2 class="text-3xl font-medium leading-[3.25rem]">Filter</h2>
    <form class="w-full">
      <div class="form-input mb-6">
        <label class="form-label">Age</label>
        <input
          v-model="age" type="range" :min="62"
          :max="99"
        >
        <p class="form-hint">{{ age }} to 99+</p>
      </div>
      <div class="form-input">
        <label class="form-label">Lien Amount</label>
        <input
          v-model="money" type="range" :min="4000"
          :max="80000" :step="1000"
        >
        <p class="form-hint">${{ money }} to $80000+</p>
      </div>
      <div class="form-input mt-6">
        <label class="form-label">State</label>
        <XSelect
          v-model="state"
          class="select select-md"
          :options="states"
        />
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import XSelect from '@/components/gds2/XSelect.vue';
import {ref} from 'vue';

const states = ref(['Alaska', 'Alabama', 'Arkansas', 'American Samoa', 'Arizona', 'California', 'Colorado', 'Connecticut', 'District of Columbia', 'Delaware', 'Florida', 'Georgia', 'Guam', 'Hawaii', 'Iowa', 'Idaho', 'Illinois', 'Indiana', 'Kansas', 'Kentucky', 'Louisiana', 'Massachusetts', 'Maryland', 'Maine', 'Michigan', 'Minnesota', 'Missouri', 'Mississippi', 'Montana', 'North Carolina', 'North Dakota', 'Nebraska', 'New Hampshire', 'New Jersey', 'New Mexico', 'Nevada', 'New York', 'Ohio', 'Oklahoma', 'Oregon', 'Pennsylvania', 'Puerto Rico', 'Rhode Island', 'South Carolina', 'South Dakota', 'Tennessee', 'Texas', 'Utah', 'Virginia', 'Virgin Islands', 'Vermont', 'Washington', 'Wisconsin', 'West Virginia', 'Wyoming']);
const state = ref(states.value[states.value.indexOf('Nevada')]);
const age = ref(62);
const money = ref(20000);
</script>
