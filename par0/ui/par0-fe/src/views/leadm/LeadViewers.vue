<template>
  <div
    v-if="uniqueViewerNames.length > 0"
    class="leadViewers"
  >
    <XPopover
      class="shadow-xl" offset="0"
      position="bottom"
    >
      <template #default="{open}">
        <XPopoverButton
          class="outline-0"
        >
        <span
          class="material-icons text-primary-500"
        >visibility</span>
          <span
            class="shadow text-[0.625rem] text-center font-medium absolute top-0 -right-1/2 leading-[0] px-[0.188rem] py-1.5 bg-ui-200 rounded-lg border border-solid border-ui-300"
          >{{ uniqueViewerNames.length
            }}</span>
        </XPopoverButton>
      </template>
      <template #content>
        <div>
          <div v-for="(item, index) in uniqueViewerNames"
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
import { useLeadStore } from "@/stores/leadStore";
import { storeToRefs } from "pinia";
import XPopover from "@/components/gds2/XPopover.vue";
import XPopoverButton from "@/components/gds2/XPopoverButton.vue";

const leadStore = useLeadStore();
const { leadDetail, uniqueViewerNames } = storeToRefs(leadStore);

</script>

<style lang="scss" scoped>
.popper-pointer {
  cursor: pointer;
}
</style>
