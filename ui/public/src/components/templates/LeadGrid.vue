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
  <div v-else-if="type === 'list-item'" class="flex flex-col">
    <Lead
      v-for="(lead, index) in leadList"
      :key="lead.id"
      :ldindex="index"
      :minimized="false"
      :type="type"
    />
  </div>
</template>

<script lang="ts" setup>
import Lead from '@/components/elements/Lead.vue';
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
withDefaults(defineProps<Props>(), {
  type: 'card',
})
</script>
