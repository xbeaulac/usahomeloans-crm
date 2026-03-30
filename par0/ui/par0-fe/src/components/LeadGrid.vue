<template>
  <div v-if="type === 'card'" class="grid grid-cols-3 gap-6">
    <Lead
      v-for="(lead, index) in leadList"
      :key="lead.id"
      :ldindex="index"
      :minimized="false"
      :type="type"
    />
  </div>
  <table v-else-if="type === 'list-item'" class="table-auto">
    <thead>
      <tr
        class="h-12 text-ui-700 border-b border-solid border-ui-300"
      >
        <th class="px-4 font-normal text-base text-left">Lead</th>
        <th class="px-4 font-normal text-base text-left">Status</th>
        <th class="px-4 font-normal text-base text-left">Lien Amount</th>
        <th class="px-4 font-normal text-base text-left">Address</th>
      </tr>
    </thead>
    <tbody>
      <Lead
        v-for="(lead, index) in leadList"
        :key="lead.id"
        :ldindex="index"
        :minimized="false"
        :type="type"
      />
    </tbody>
  </table>
</template>

<script lang="ts" setup>
import Lead from '@/components/Lead.vue';
import {useLeadStore} from '@/stores/leadStore';
import {onMounted} from 'vue';
import {storeToRefs} from 'pinia';

const leadStore = useLeadStore();
const {leadList} = storeToRefs(leadStore);

onMounted(() => {
  console.log('LeadGrid Mounted');
  window.scrollTo(0, 0);
  // leadStore.leadListLoad();
});

interface Props {
  type?: 'card' | 'list-item';
}

defineProps<Props>();
</script>
