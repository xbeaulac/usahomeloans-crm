<template>
  <div class="flex flex-col gap-6">
    <div class="flex items-center gap-3">
      <!--      <div class="flex">-->
      <!--        <XSelect-->
      <!--          v-model="assignmentDisplay" :options="['My', 'All']"-->
      <!--          unfold-icon-class="fill-primary-500"-->
      <!--          class="select-borderless text-3xl font-medium text-primary-500 pl-0"-->
      <!--        />-->
      <h2 class="text-3xl font-medium text-ui-900">Tasks</h2>
      <!--      </div>-->
      <XAutocomplete
        v-model="state"
        placeholder="All States"
        :options="[null].concat(statesList)"
        class="ml-auto"
      />
      <XPopover position="bottom" offset="2" panel="shadow-xl">
        <template #default="{open}">
          <XPopoverButton
            class="btn btn-secondary shadow-none w-48 justify-between transition-[background-color]"
            :class="{'text-ui-700': lienAmountRangeText === 'Lien Amount'}"
          >
            {{ lienAmountRangeText }}
            <span class="material-icons">{{ open ? 'arrow_drop_up' : 'arrow_drop_down' }}</span>
          </XPopoverButton>
        </template>
        <template #content>
          <form class="flex items-center gap-4 w-80 p-2">
            <div class="form-input form-input-sm">
              <label class="form-label">Minimum</label>
              <XAutocomplete
                v-model="minLienAmount"
                custom-value
                :options="minLienAmountsFormatted"
                placeholder="No Min"
              />
            </div>
            <span class="text-base text-ui-700">to</span>
            <div class="form-input form-input-sm">
              <label class="form-label">Maximum</label>
              <XAutocomplete
                v-model="maxLienAmount"
                custom-value
                :options="maxLienAmountsFormatted"
                placeholder="No Max"
              />
            </div>
          </form>
        </template>
      </XPopover>
      <XSegmentedControl
        v-slot="{segment}" v-model="taskDisplay"
        name="lead-display-mode"
        :segments="Object.keys(taskDisplaySegments)"
        class="segmented-control-square"
      >
        <label :for="segment" class="flex justify-center items-center">
          <span class="material-icons">{{
            taskDisplaySegments[segment]
          }}</span>
        </label>
      </XSegmentedControl>
    </div>
    <TaskGrid :type="taskDisplay" />
  </div>
</template>

<script setup lang="ts">
import {computed, Ref, ref, watch} from 'vue';
import XSegmentedControl from '@/components/gds2/XSegmentedControl.vue';
import XPopover from '@/components/gds2/XPopover.vue';
import XPopoverButton from '@/components/gds2/XPopoverButton.vue';
import XAutocomplete from '@/components/gds2/XAutocomplete.vue';
import {formatMoney, abbrevMoney, currencyToNum} from '@/common/formatters';
import {useLeadStore} from '@/stores/leadStore';
import {storeToRefs} from 'pinia';
import {stateNameToAbbrev, stateAbbrevToName, statesList} from '@/common/utils';
import TaskGrid from '@/components/TaskGrid.vue';

const leadStore = useLeadStore();
const {filter, filterPreferences} = storeToRefs(leadStore);

// init filter preferences
if ('filterPreferences' in localStorage) {
  filterPreferences.value = JSON.parse(localStorage.filterPreferences);
  // console.log(JSON.parse(localStorage.filterPreferences));
} else {
  filterPreferences.value['minLienAmount'] = ('minLienAmount' in filterPreferences.value) ? filterPreferences.value['minLienAmount'] : null;
  filterPreferences.value['maxLienAmount'] = ('maxLienAmount' in filterPreferences.value) ? filterPreferences.value['maxLienAmount'] : null;
  filterPreferences.value['state'] = ('state' in filterPreferences.value) ? filterPreferences.value['state'] : null;
  localStorage.setItem('filterPreferences', JSON.stringify(filterPreferences.value));
}

const minLienAmount: Ref<number | null> = ref(filterPreferences.value['minLienAmount']);
const maxLienAmount: Ref<number | null> = ref(filterPreferences.value['maxLienAmount']);
const state: Ref<string | null> = ref(filterPreferences.value['state']);

const minLienAmounts = computed(() => {
  return [null, 25000, 50000, 100000, 250000, 500000, 750000, 1000000].filter(amt => amt ? amt < (currencyToNum(maxLienAmount.value) || Infinity) : true);
});
const maxLienAmounts = computed(() => {
  return [null, 50000, 100000, 250000, 500000, 750000, 1000000, 1500000, 2000000].filter(amt => amt ? amt > currencyToNum(minLienAmount.value) : true);
});
const minLienAmountsFormatted = computed(() => {
  return minLienAmounts.value.map(lienAmount => lienAmount ? formatMoney(lienAmount) : lienAmount);
});
const maxLienAmountsFormatted = computed(() => {
  return maxLienAmounts.value.map(lienAmount => lienAmount ? formatMoney(lienAmount) : lienAmount);
});

const lienAmountRangeText = computed(() => {
  if ((!maxLienAmount.value || maxLienAmount.value === Infinity) && (!minLienAmount.value || minLienAmount.value === 0)) {
    return 'Lien Amount';
  } else if ((!maxLienAmount.value || maxLienAmount.value === Infinity) && (minLienAmount.value && minLienAmount.value !== 0)) {
    return `> $${abbrevMoney(minLienAmount.value, 2)}`;
  } else if ((maxLienAmount.value && maxLienAmount.value !== Infinity) && (!minLienAmount.value || minLienAmount.value === 0)) {
    return `< $${abbrevMoney(maxLienAmount.value, 2)}`;
  }
  return `$${abbrevMoney(minLienAmount.value, 2)} - $${abbrevMoney(maxLienAmount.value, 2)}`;
});

//watcher watches refs that affect the filter
watch([minLienAmount, maxLienAmount, state], () => {
  //assigning a predicate function to the filter ref
  filter.value = lead => {

    //changing filter preference object to reflect change in refs, converting to comparable values for conditions
    filterPreferences.value['minLienAmount'] = currencyToNum(minLienAmount.value) || 0;
    filterPreferences.value['maxLienAmount'] = currencyToNum(maxLienAmount.value) || Infinity;
    filterPreferences.value['state'] = state.value ? stateNameToAbbrev[state.value] : lead.addr?.state;

    //condition variable determines whether a lead passes through the filter or not
    let condition: boolean = true;
    if (lead.loanAmount) {
      //"&&" chains conditions to the condition variable
      condition = condition && (lead.loanAmount >= filterPreferences.value['minLienAmount']);
      condition = condition && (lead.loanAmount <= filterPreferences.value['maxLienAmount']);
    }
    condition = condition && (lead.addr?.state === (filterPreferences.value['state']));

    //reverting conversion of refs in filter preference object for consistent values in the ui
    filterPreferences.value['minLienAmount'] = filterPreferences.value['minLienAmount'] === 0 ? null : formatMoney(filterPreferences.value['minLienAmount']);
    filterPreferences.value['maxLienAmount'] = filterPreferences.value['maxLienAmount'] === Infinity ? null : formatMoney(filterPreferences.value['maxLienAmount']);
    filterPreferences.value['state'] = filterPreferences.value['state'] === lead.addr?.state ? null : stateAbbrevToName[filterPreferences.value['state']];
    localStorage.setItem('filterPreferences', JSON.stringify(filterPreferences.value));
    return condition;
  };
}, {immediate: true});

const taskDisplaySegments = ref({
  card: 'view_week',
  'list-item': 'view_headline'
});
const taskDisplay: Ref<'card' | 'list-item'> = ref('list-item');
const assignmentDisplay: Ref<'My' | 'All'> = ref('My');
</script>
