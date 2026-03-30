<template>
  <div
    v-if="type === 'card'"
    class="grid bg-ui-100 shadow-lg rounded-lg p-4 cursor-pointer transition"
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
  <div
    v-else-if="type === 'list-item'" class="grid grid-cols-[3fr_1fr_1fr] hover:bg-ui-100 hover:shadow-lg rounded-lg items-center cursor-pointer transition py-3 px-4"
  >
    <div class="flex flex-col">
      <h4 class="font-medium text-lg">
        {{ leadList[props.ldindex].firstName }}
        {{ leadList[props.ldindex].lastName }}
      </h4>
      <p class="text-sm text-ui-800">Some address here</p>
    </div>
    <StatusTag
      :bg-color="LeadStateToColor[leadList[props.ldindex].state]"
    >
      {{ LeadStateToText[leadList[props.ldindex].state] }}
    </StatusTag>
    <h5 class="text-base justify-self-end">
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
</template>

<script lang="ts" setup>
import router from '@/router';
import StatusTag from '@/components/elements/StatusTag.vue';
import {useLeadStore} from '@/stores/leadStore';
import {LeadStateToText, LeadStateToColor} from '@/types/lead-types';
import {storeToRefs} from 'pinia';

const leadStore = useLeadStore();
const {leadList, leadDetail} = storeToRefs(leadStore);

interface Props {
  minimized?: boolean;
  ldindex: number;
  type?: 'card' | 'list-item'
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
