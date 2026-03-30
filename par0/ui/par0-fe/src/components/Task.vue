<template>
  <div
    class="grid grid-cols-[1fr_auto] grid-rows-[auto_auto] px-3 py-2 bg-ui-200/50 rounded-lg border border-solid border-ui-300 hover:bg-ui-100 mb-4 cursor-pointer transition"
    @mouseenter="showEllipsis = true"
    @mouseleave="showEllipsis = false"
  >
    <div
      class="flex items-center gap-2"
      @click="showModal('taskDetail'+taskNum)"
    >
      <p class="text-lg font-medium">{{ task.title }}</p>
      <!--      <div-->
      <!--        v-if="task.state === 'New'"-->
      <!--        class="self-start material-icons h-2 w-2 rounded-full bg-red-500"-->
      <!--      />-->
      <p class="text-ui-700 text-xs">{{ createDate }}</p>
    </div>
    <Transition>
      <XPopover position="lower-left" offset="0" class="shadow-xl">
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
    </Transition>
    <p
      class="text-sm text-ui-800" @click="showModal('taskDetail'+taskNum)"
      v-html="task.desc"
    />

    <XModal v-model="isEditTaskOpen" title="Edit Task">
      <div class="flex flex-col gap-4">
        <div class="form-input">
          <label class="form-label">Title</label>
          <input
            :value="taskTitle"
            type="text"
            class="input"
            @input="$emit('update:taskTitle', $event.target.value)"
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
  </div>
</template>

<script lang="ts" setup>
import {ITask} from '@/types/lead-types';
import {computed, ref} from 'vue';
import XModal from '@/components/gds2/XModal.vue';
import XEditor from '@/components/gds2/XEditor.vue';
import XEditorButton from '@/components/gds2/XEditorButton.vue';
import XPopover from '@/components/gds2/XPopover.vue';
import XPopoverButton from '@/components/gds2/XPopoverButton.vue';
import {useLeadStore} from '@/stores/leadStore';

const leadStore = useLeadStore();
const {saveTask} = leadStore;

interface Props {
  task: ITask;
  taskDesc: ITask['desc'];
  taskTitle: ITask['title'];
}

const props = defineProps<Props>();
const emit = defineEmits(['update:taskDesc', 'update:taskTitle']);

const saveLeadTask = (task: ITask) => {
  saveTask(task);
  // Close modal on successful save (hard-coded for now)
  // Show error in modal if save fails. Why/how would it fail? Dunno
  isEditTaskOpen.value = false;
};

const taskDesc = computed({
  get() {
    return props.taskDesc;
  },
  set(value) {
    emit('update:taskDesc', value);
  }
});
const createDate = computed(() => {
  const date = new Date(props.task.createDt);
  return Intl.DateTimeFormat(navigator.language).format(date);
});
const isEditTaskOpen = ref(false);
const showEllipsis = ref(false);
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
