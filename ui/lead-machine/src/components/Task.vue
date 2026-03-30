<template>
  <div
    v-if="type === 'card'"
    class="grid grid-cols-[1fr_auto] grid-rows-[auto_auto] px-3 py-2 bg-ui-200/50 rounded-lg border border-solid border-ui-300 hover:bg-ui-100 mb-4 cursor-pointer transition  focus-visible:outline focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-primary-500 focus-visible:transition-none"
    tabindex="1"
    @mouseenter="showEllipsis = true"
    @mouseleave="showEllipsis = false"
    @click.self="isDetailOpen = true"
  >
    <div
      class="flex flex-col justify-center items-start gap-x-2"
      @click="isDetailOpen = true"
    >
      <p class="text-lg font-medium">{{ task.title }}</p>
      <p
        v-if="formattedDueDate"
        class="text-ui-700 text-xs -mt-0.5 mb-0.5 flex justify-start items-center"
      >
        <span class="mr-0.5">{{ formattedStartDate || createDate }}</span>
        <span class="material-icons text-xs h-[1.125rem]">double_arrow</span>
        <span class="ml-0.5">{{ formattedDueDate }}</span>
      </p>
    </div>
    <XPopover position="lower-left" offset="0" panel="shadow-xl">
      <template #default="{open}">
        <XPopoverButton
          class="btn btn-sm btn-borderless btn-square translate-x-[20%] -translate-y-0.5 opacity-0 transition-[opacity]"
          :class="{'opacity-100': showEllipsis || open}"
        >
          <span class="material-icons text-lg">more_vert</span>
        </XPopoverButton>
      </template>
      <template #content>
        <div class="flex flex-col gap-1">
          <button class="btn btn-primary w-full justify-start">
            <span class="material-icons text-white">check</span>
            Complete
          </button>
          <button
            class="btn btn-borderless w-full justify-start"
            @click="isEditTaskOpen = true"
          >
            <span class="material-icons text-white">edit</span>
            Edit Task
          </button>
          <button class="btn btn-borderless w-full justify-start">
            <span class="material-icons text-white">delete</span>
            Remove
          </button>
        </div>
      </template>
    </XPopover>
    <p
      class="text-sm text-ui-800"
      @click="isDetailOpen = true"
      v-html="task.desc"
    />
  </div>
  <tr
    v-else-if="type === 'list-item'"
    tabindex="1"
    class="h-12 border-b border-solid border-b-ui-300 transition-colors hover:bg-ui-200/50 hover:cursor-pointer"
    @click="isDetailOpen = true"
  >
    <td
      class="px-4"
      :class="{'border-l-4 border-l-primary-500 pl-3 pr-4': isDetailOpen}"
    >
      <StatusTag
        :bg-color="TaskStateToColor[task.state]"
      >
        {{ task.state }}
      </StatusTag>
    </td>
    <td class="px-4 text-base">{{ task.title }}</td>
    <td class="px-4 text-base text-ui-800" v-html="task.desc" />
  </tr>

  <XModal v-model="isEditTaskOpen" title="Edit Task">
    <div class="flex flex-col gap-4">
      <div class="form-input">
        <label class="form-label">Title</label>
        <input
          v-model="taskTitle"
          type="text"
          class="input"
        >
      </div>
      <div class="form-input">
        <label class="form-label">Description</label>
        <XEditor v-slot="{ editor }" v-model="taskDesc">
          <XEditorButton :editor="editor" type="bold" />
          <XEditorButton :editor="editor" type="italic" />
          <XEditorButton :editor="editor" class="ml-auto" type="@" />
        </XEditor>
      </div>
      <div class="flex gap-4">
        <div class="form-input">
          <label class="form-label">Start Date</label>
          <XPopover position="top-right" class="w-full">
            <XPopoverButton
              class="input w-full flex justify-between items-center"
            >
              {{
                formattedStartDate || 'Select start date'
              }} <span
                class="material-icons text-xl"
              >today</span>
            </XPopoverButton>
            <template #content>
              <XDatePicker v-model="startDate" />
            </template>
          </XPopover>
        </div>
        <div class="form-input">
          <label class="form-label">Due Date</label>
          <XPopover position="top-right" class="w-full">
            <XPopoverButton
              class="input w-full flex justify-between items-center"
            >
              {{
                formattedDueDate || 'Select due date'
              }} <span
                class="material-icons text-xl"
              >today</span>
            </XPopoverButton>
            <template #content>
              <XDatePicker v-model="dueDate" />
            </template>
          </XPopover>
        </div>
      </div>
      <div class="form-input">
        <label class="form-label">Assignee</label>
        <XAutocomplete v-model="selection" property="name" :options="people" />
      </div>
      <div class="flex gap-2 mt-4">
        <button
          class="btn btn-borderless ml-auto"
          @click="isEditTaskOpen = false"
        >
          Cancel
        </button>
        <button class="btn btn-primary" @click="saveLeadTask(task)">
          Save
        </button>
      </div>
    </div>
  </XModal>
  <XModal v-model="isDetailOpen" title="Task">
    <TaskDetail
      v-model="isDetailOpen"
      :index="index"
    />
  </XModal>
</template>

<script lang="ts" setup>
import {ITask, TaskStateToColor} from '@/types/lead-types';
import {computed, Ref, ref} from 'vue';
import XModal from '@/components/gds2/XModal.vue';
import XEditor from '@/components/gds2/XEditor.vue';
import XEditorButton from '@/components/gds2/XEditorButton.vue';
import XPopover from '@/components/gds2/XPopover.vue';
import XPopoverButton from '@/components/gds2/XPopoverButton.vue';
import {useLeadStore} from '@/stores/leadStore';
import XDatePicker from '@/components/gds2/XDatePicker.vue';
import XAutocomplete from '@/components/gds2/XAutocomplete.vue';
import TaskDetail from '@/views/leadm/TaskDetail.vue';
import StatusTag from '@/components/StatusTag.vue';

const leadStore = useLeadStore();
const {saveTask, leadDetail} = leadStore;

interface Props {
  type: 'card' | 'list-item';
  index: number;
}

const props = defineProps<Props>();
const emit = defineEmits(['update:taskDesc', 'update:taskTitle']);

const task: Ref<ITask> = ref(leadDetail.tasks[props.index]);

const saveLeadTask = (task: ITask) => {
  saveTask(task);
  // Close modal on successful save (hard-coded for now)
  // Show error in modal if save fails. Why/how would it fail? Dunno
  isEditTaskOpen.value = false;
};

const taskTitle = computed({
  get() {
    return task.value.title;
  },
  set(value) {
    task.value.title = value;
  }
});
const taskDesc = computed({
  get() {
    return task.value.desc;
  },
  set(value) {
    task.value.desc = value;
  }
});
const createDate = computed(() => {
  return new Date(task.value.createDt).toLocaleString(navigator.language, {dateStyle: 'short'});
});
const isEditTaskOpen = ref(false);
const isDetailOpen = ref(false);
const showEllipsis = ref(false);

// const dueDate: Ref<null | string | Date> = ref(typeof task.value.dueDt === 'string' ? new Date(task.value.dueDt) : task.value.dueDt || null);
// const startDate: Ref<null | string | Date> = ref(typeof task.value.startDt === 'string' ? new Date(task.value.startDt) : task.value.startDt || null);
const dueDate = computed({
  get() {
    return typeof task.value.dueDt === 'string' ? new Date(task.value.dueDt) : task.value.dueDt || null;
  },
  set(value) {
    task.value.dueDt = value;
  }
});
const startDate = computed({
  get() {
    return typeof task.value.startDt === 'string' ? new Date(task.value.startDt) : task.value.startDt || null;
  },
  set(value) {
    task.value.startDt = value;
  }
});

const formattedStartDate = computed(() => {
  return startDate.value?.toLocaleString(navigator.language, {dateStyle: 'short'});
});
const formattedDueDate = computed(() => {
  return dueDate.value?.toLocaleString(navigator.language, {dateStyle: 'short'});
});

const people = [
  {id: 1, name: 'Wade Cooper'},
  {id: 2, name: 'Arlene Mccoy'},
  {id: 3, name: 'Devon Webb'},
  {id: 4, name: 'Tom Cook'},
  {id: 5, name: 'Tanya Fox'},
  {id: 6, name: 'Hellen Schmidt'},
];
const selection = ref(people[0]);
</script>

<style scoped>
.v-enter-active,
.v-leave-active {
  transition: opacity 150ms cubic-bezier(0.4, 0, 0.2, 1);
}

.v-enter-from,
.v-leave-to {
  opacity: 0;
}
</style>
