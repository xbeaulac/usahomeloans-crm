<template>
  <div
    v-if="uniqueViewerNames.length > 0"
    class="leadViewers"
  >
    <XPopover
      panel="shadow-xl" offset="1"
      position="bottom"
    >
      <template #default>
        <XPopoverButton
          class="outline-0"
        >
          <XAvatarGroup :usernames="uniqueViewerNames" />
        </XPopoverButton>
      </template>
      <template #content>
        <div>
          <div
            v-for="(item, index) in uniqueViewerNames"
            :key="item"
            :data-index="index"
            class="justify-start whitespace-nowrap"
          >
            {{ item }}
          </div>
        </div>
      </template>
    </XPopover>
  </div>
</template>

<script lang="ts" setup>
import {useLeadStore} from '@/stores/leadStore';
import {storeToRefs} from 'pinia';
import XPopover from '@/components/gds2/XPopover.vue';
import XPopoverButton from '@/components/gds2/XPopoverButton.vue';
import XAvatarGroup from '@/components/gds2/XAvatarGroup.vue';

const leadStore = useLeadStore();
const {uniqueViewerNames} = storeToRefs(leadStore);
</script>

<style lang="scss" scoped>
.popper-pointer {
  cursor: pointer;
}
</style>
