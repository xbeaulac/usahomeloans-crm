<template>
  <div v-if="type === 'card'" class="grid grid-cols-3 gap-6">
    <Task
      v-for="(task, i) in leadDetail.tasks"
      :key="task.id + '#' + task.rk"
      :type="type"
      :index="i"
    />
  </div>
  <table v-else-if="type === 'list-item'" class="table-auto">
    <thead>
      <tr
        class="h-12 text-ui-700 border-b border-solid border-ui-300"
      >
        <th class="px-4 font-normal text-base text-left">Status</th>
        <th class="px-4 font-normal text-base text-left">Title</th>
        <th class="px-4 font-normal text-base text-left">Description</th>
      </tr>
    </thead>
    <tbody>
      <Task
        v-for="(task, i) in leadDetail.tasks"
        :key="task.id + '#' + task.rk"
        :type="type"
        :index="i"
      />
    </tbody>
  </table>
</template>

<script lang="ts" setup>
import {useLeadStore} from '@/stores/leadStore';
import {onMounted} from 'vue';
import {storeToRefs} from 'pinia';
import Task from '@/components/Task.vue';

const leadStore = useLeadStore();
const {leadDetail} = storeToRefs(leadStore);

onMounted(() => {
  window.scrollTo(0, 0);
});

interface Props {
  type?: 'card' | 'list-item';
}

defineProps<Props>();
</script>
