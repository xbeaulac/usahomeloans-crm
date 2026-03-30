<template>
  <div class="flex flex-col">
    <input
      v-model="taskTitle" type="text"
      class="input bg-transparent text-3xl border-ui-100 font-medium text-ui-900 indent-0 -translate-x-0.5 mb-1 px-1.5 -mx-1.5 hover:bg-ui-200 focus-visible:hover:bg-ui-100"
    >
    <p
      class="text-ui-700 text-sm mb-2 flex justify-start items-center"
    >
      <XPopover position="bottom-left" class="w-fit">
        <XPopoverButton
          class="mr-0.5 px-1 -mx-1 rounded-lg select-none transition hover:bg-ui-200 hover:cursor-pointer focus-visible:outline-0"
        >
          {{ formattedStartDate || createDate }}
        </XPopoverButton>
        <template #content>
          <XDatePicker v-model="startDate" />
        </template>
      </XPopover>
      <span class="material-icons text-xs h-[1.125rem]">double_arrow</span>
      <XPopover position="bottom-left" class="w-fit">
        <XPopoverButton
          class="ml-0.5 px-1 -mx-1 rounded-lg select-none transition hover:bg-ui-200 hover:cursor-pointer focus-visible:outline-0"
        >
          {{ formattedDueDate || 'Add Due Date...' }}
        </XPopoverButton>
        <template #content>
          <XDatePicker v-model="dueDate" />
        </template>
      </XPopover>
    </p>

    <XEditor
      v-slot="{ editor }" v-model="taskDesc"
      class="border-ui-100 px-1.5 -mx-1.5 pt-0.5 -mt-0.5 hover:bg-ui-200 active:bg-ui-100"
      editor-content-class="p-0"
      :editor-toolbar-class="descEditorFocused ? 'flex px-1.5 pt-1.5' : 'h-[2.875rem] px-1.5 pt-1.5'"
      @focused="(x) => descEditorFocused = x"
    >
      <TransitionRoot
        :show="descEditorFocused" as="div" class="flex w-full"
        enter="transition" enter-from="opacity-0"
        enter-to="opacity-100" leave="transition"
        leave-from="opacity-100" leave-to="opacity-0"
      >
        <XEditorButton :editor="editor" type="bold" />
        <XEditorButton :editor="editor" type="italic" />
        <XEditorButton :editor="editor" class="ml-auto" type="@" />
      </TransitionRoot>
    </XEditor>

    <div class="form-input mb-16">
      <label class="form-label">Assignee</label>
      <XAutocomplete v-model="selection" property="name" :options="people" />
    </div>

    <div
      class="flex items-end gap-2 mt-auto"
    >
      <div class="form-input">
        <label class="form-label">Status</label>
        <XSelect
          v-model="status"
          container-class="w-32"
          :options="['To Do', 'In Progress', 'Done']"
        />
      </div>
      <button
        class="btn btn-borderless ml-auto"
        @click="editing.forEach((value, key, m) => m.set(key, false))"
      >
        Cancel
      </button>
      <button class="btn btn-primary" @click="saveLeadTask(task)">
        Save
      </button>
    </div>
  </div>
</template>

<script lang="ts" setup>
import XEditor from '@/components/gds2/XEditor.vue';
import XEditorButton from '@/components/gds2/XEditorButton.vue';
import XPopover from '@/components/gds2/XPopover.vue';
import XPopoverButton from '@/components/gds2/XPopoverButton.vue';
import XDatePicker from '@/components/gds2/XDatePicker.vue';
import XAutocomplete from '@/components/gds2/XAutocomplete.vue';
import {useLeadStore} from '@/stores/leadStore';
import {ITask, TaskState} from '@/types/lead-types';
import {computed, Ref, ref} from 'vue';
import {TransitionRoot} from '@headlessui/vue';
import XSelect from '@/components/gds2/XSelect.vue';
import {state} from 'vue-tsc/out/shared';

const leadStore = useLeadStore();
const {saveTask, leadDetail} = leadStore;

interface Props {
  index: number;
  modelValue: boolean;
}

const props = defineProps<Props>();
const emit = defineEmits(['update:modelValue']);

const task: Ref<ITask> = ref(leadDetail.tasks[props.index]);
const descEditorFocused: Ref<boolean> = ref(false);

const taskTitle = ref(task.value.title);
const taskDesc = ref(task.value.desc);
const dueDate: Ref<null | string | Date> = ref(typeof task.value.dueDt === 'string' ? new Date(task.value.dueDt) : task.value.dueDt || null);
const startDate: Ref<null | string | Date> = ref(typeof task.value.startDt === 'string' ? new Date(task.value.startDt) : task.value.startDt || null);
const status: Ref<TaskState> = ref(task.value.state);

const isDetailOpen = computed({
  get() {
    return props.modelValue;
  },
  set(value) {
    emit('update:modelValue', value);
  }
});

const saveLeadTask = (task: ITask) => {
  const taskUpdates: Partial<ITask> = {
    title: taskTitle.value,
    desc: taskDesc.value,
    dueDt: dueDate.value,
    startDt: startDate.value,
    state: status.value
  };
  saveTask(Object.assign(task, taskUpdates));
  // Close modal on successful save (hard-coded for now)
  // Show error in modal if save fails. Why/how would it fail? Dunno
  isDetailOpen.value = false;
};

const formattedStartDate = computed(() => {
  return startDate.value?.toLocaleString(navigator.language, {dateStyle: 'short'});
});
const formattedDueDate = computed(() => {
  return dueDate.value?.toLocaleString(navigator.language, {dateStyle: 'short'});
});
const createDate = computed(() => {
  return new Date(task.value.createDt).toLocaleString(navigator.language, {dateStyle: 'short'});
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
