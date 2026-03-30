<template>
  <div class="grid grid-cols-3 gap-4 mb-8">
    <div>
      <div class="h-10 flex items-center justify-between mb-2">
        <h4 class="text-xl">To Do</h4>
        <button class="btn btn-borderless btn-square">
          <span class="material-icons">add</span>
        </button>
      </div>
      <Task
        v-for="(task, i) in leadDetail.tasks"
        :key="task.id + '#' + task.rk"
        type="card"
        :index="i"
      />
    </div>
    <div>
      <div class="h-10 flex items-center justify-between mb-2">
        <h4 class="text-xl">In Progress</h4>
      </div>
      <Task
        v-for="(task, i) in leadDetail.tasks"
        :key="task.id + '#' + task.rk"
        type="card"
        :index="i"
      />
    </div>
    <div>
      <div class="h-10 flex items-center justify-between mb-2">
        <h4 class="text-xl">Done</h4>
      </div>
      <Task
        v-for="(task, i) in leadDetail.tasks"
        :key="task.id + '#' + task.rk"
        type="card"
        :index="i"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import {useLeadStore} from '@/stores/leadStore';
import {storeToRefs} from 'pinia';
import Task from '@/components/Task.vue';

const leadStore = useLeadStore();
const {leadDetail} = storeToRefs(leadStore);
</script>
