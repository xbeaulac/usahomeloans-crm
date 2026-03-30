<template>
  <div
    v-if="type === 'card'"
    class="grid rounded-lg p-4 cursor-pointer border border-solid border-ui-300 bg-ui-200/50 hover:bg-ui-100 transition"
    @click="openDetail()"
  >
    <h4 class="text-xl font-medium">
      {{ filteredLeadList[props.ldindex].firstName }}
      {{ filteredLeadList[props.ldindex].lastName }}
    </h4>
    <div class="flex gap-1 items-center">
      <StatusTag
        :bg-color="LeadStateToColor[filteredLeadList[props.ldindex].state]"
      >
        {{ LeadStateToText[filteredLeadList[props.ldindex].state] }}
      </StatusTag>
      <h5 class="text-base">
        {{
          new Intl.NumberFormat("en-US", {
            style: "currency",
            currency: "USD",
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
          }).format(filteredLeadList[props.ldindex].loanAmount)
        }}
      </h5>
    </div>
  </div>
  <tr
    v-else-if="type === 'list-item'"
    class="h-12 border-b border-solid border-ui-300 transition-colors hover:bg-ui-200/50 hover:cursor-pointer"
    @click="openDetail()"
  >
    <td class="px-4">
      <StatusTag
        :bg-color="LeadStateToColor[filteredLeadList[props.ldindex].state]"
      >
        {{ LeadStateToText[filteredLeadList[props.ldindex].state] }}
      </StatusTag>
    </td>
    <td class="px-4 text-base">
      {{ filteredLeadList[props.ldindex].firstName }}
      {{ filteredLeadList[props.ldindex].lastName }}
    </td>
    <td class="px-4 text-base justify-self-end">
      {{
        new Intl.NumberFormat("en-US", {
          style: "currency",
          currency: "USD",
          minimumFractionDigits: 0,
          maximumFractionDigits: 0
        }).format(filteredLeadList[props.ldindex].loanAmount)
      }}
    </td>
    <td class="px-4 text-sm text-ui-800">
      {{ filteredLeadList[props.ldindex].addr?.county }}
    </td>
    <td class="px-4 text-sm text-ui-800">
      {{ filteredLeadList[props.ldindex].addr?.city }}
    </td>
    <td class="px-4 text-sm text-ui-800">
      {{ filteredLeadList[props.ldindex].addr?.state }}
    </td>
  </tr>
</template>

<script lang="ts" setup>
import router from '@/router';
import StatusTag from '@/components/StatusTag.vue';
import {useLeadStore} from '@/stores/leadStore';
import {LeadStateToText, LeadStateToColor} from '@/types/lead-types';
import {storeToRefs} from 'pinia';

const leadStore = useLeadStore();
const {filteredLeadList, leadDetail} = storeToRefs(leadStore);

interface Props {
  ldindex: number;
  type?: 'card' | 'list-item';
}

const props = withDefaults(defineProps<Props>(), {
  ldindex: 0,
  type: 'card'
});

const openDetail = () => {
  leadDetail.value = filteredLeadList.value[props.ldindex];
  router.push({
    name: 'LeadDetailOverview',
    params: {id: filteredLeadList.value[props.ldindex].id}
  });
};

</script>
