<template>
  <div class="flex flex-col">
    <div class="form-toggle">
      <XToggle @click="toggleTheme" />
      <label class="form-label">Dark Theme</label>
    </div>
    <p class="text-sm text-ui-700">
      Version {{ appVersion }}
    </p>
    <XSegmentedControl
      v-model="selectedSegment"
      :segments="['one', 'two', 'three']" name="radio"
    />
    <XSegmentedControl
      v-model="selectedSegment2"
      :segments="['four', 'five', 'six']"
      class="segmented-control-sm" name="radio2"
    />
    <XPopover>
      <XPopoverButton class="btn btn-primary">
        {{ now }}
      </XPopoverButton>
      <template #content>
        <XDatePicker v-model="now" />
      </template>
    </XPopover>
  </div>
</template>

<script setup lang="ts">
import XToggle from '@/components/gds2/XToggle.vue';
import {useUIStore} from '@/stores/gds/uiStore';
import XSegmentedControl from '@/components/gds2/XSegmentedControl.vue';
import {ref} from 'vue';
import XPopover from '@/components/gds2/XPopover.vue';
import XPopoverButton from '@/components/gds2/XPopoverButton.vue';
import XDatePicker from '@/components/gds2/XDatePicker.vue';

const uiStore = useUIStore();
const {toggleTheme} = uiStore;

const selectedSegment = ref('two');
const selectedSegment2 = ref('four');

const now = ref(new Date());

const appVersion = import.meta.env.VITE_APP_VERSION;
</script>
