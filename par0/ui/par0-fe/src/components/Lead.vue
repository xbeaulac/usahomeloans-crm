<template>
  <div
    v-if="type === 'card'"
    class="grid rounded-lg p-4 cursor-pointer border border-solid border-ui-300 bg-ui-200/50 hover:bg-ui-100 transition"
    @click="openDetail()"
  >
    <h4 class="text-xl font-medium">
      {{ leadList[props.ldindex].firstName }}
      {{ leadList[props.ldindex].lastName }}
    </h4>
    <div class="flex gap-1 items-center">
      <StatusTag
        :bg-color="LeadStateToColor[leadList[props.ldindex].state]"
      >
        {{ LeadStateToText[leadList[props.ldindex].state] }}
      </StatusTag>
      <h5 class="text-base">
        {{
          new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD',
            minimumFractionDigits: 0,
            maximumFractionDigits: 0,
          }).format(leadList[props.ldindex].loanAmount)
        }}
      </h5>
    </div>
  </div>
  <tr
    v-else-if="type === 'list-item'"
    class="h-12 border-b border-solid border-ui-300 transition-colors hover:bg-ui-200/50 hover:cursor-pointer"
    @click="openDetail()"
  >
    <td class="px-4 text-base">
      {{ leadList[props.ldindex].firstName }}
      {{ leadList[props.ldindex].lastName }}
    </td>
    <td class="px-4">
      <StatusTag
        :bg-color="LeadStateToColor[leadList[props.ldindex].state]"
      >
        {{ LeadStateToText[leadList[props.ldindex].state] }}
      </StatusTag>
    </td>
    <td class="px-4 text-base justify-self-end">
      {{
        new Intl.NumberFormat('en-US', {
          style: 'currency',
          currency: 'USD',
          minimumFractionDigits: 0,
          maximumFractionDigits: 0,
        }).format(leadList[props.ldindex].loanAmount)
      }}
    </td>
    <td class="px-4 text-sm text-ui-800">Some address here</td>
  </tr>
</template>

<script lang="ts" setup>
import router from '@/router';
import StatusTag from '@/components/StatusTag.vue';
import {useLeadStore} from '@/stores/leadStore';
import {LeadStateToText, LeadStateToColor} from '@/types/lead-types';
import {storeToRefs} from 'pinia';

const leadStore = useLeadStore();
const {leadList, leadDetail} = storeToRefs(leadStore);

interface Props {
  minimized?: boolean;
  ldindex: number;
  type?: 'card' | 'list-item';
}

const props = withDefaults(defineProps<Props>(), {
  minimized: false,
  ldindex: 0,
  type: 'card',
});

const openDetail = () => {
  leadDetail.value = leadList.value[props.ldindex];
  router.push({
    name: 'LeadDetail',
    params: {id: leadList.value[props.ldindex].id}
  });
};

</script>
