<template>
  <div
    class="grid grid-cols-[1fr_auto] grid-rows-[1rem_1fr] gap-y-1 mb-4"
    @mouseenter="showEllipsis = true"
    @mouseleave="showEllipsis = false"
  >
    <div class="flex gap-2 items-top h-fit">
      <XAvatar />
      <!--      <div-->
      <!--        class="w-10 h-10 p-3 flex items-center justify-center bg-primary-100 rounded-full"-->
      <!--      >-->
      <!--        <span class="material-icons text-primary-500">smart_toy</span>-->
      <!--      </div>-->
      <h5 class="text-base mt-0.5 font-medium leading-4">
        {{ logEntry.userName }}
      </h5>
      <p class="text-xs mt-0.5 text-ui-700 leading-4">
        {{ createDate }}
      </p>
    </div>
    <Transition>
      <XPopover
        class="shadow-xl justify-self-end" offset="0"
        position="lower-left"
      >
        <template #default="{open}">
          <XPopoverButton
            :class="{'opacity-100': showEllipsis || open}"
            class="btn btn-sm btn-borderless btn-square translate-x-[20%] -translate-y-0.5  opacity-0 transition-[opacity]"
          >
            <span class="material-icons text-lg">more_vert</span>
          </XPopoverButton>
        </template>
        <template #content>
          <div class="flex flex-col gap-2">
            <button
              class="btn btn-borderless w-full justify-start"
              @click="isEditLogEntryOpen = true"
            >
              <span class="material-icons text-white">edit</span>
              Edit
            </button>
            <button v-if="logEntry.userName.localeCompare('Lead Machine') != 0"
                    class="btn btn-borderless w-full justify-start"
                    @click="deleteLogEntry"
            >
              <span class="material-icons text-white">delete</span>
              Remove
            </button>
          </div>
        </template>
      </XPopover>
    </Transition>
    <p
      class="text-base text-ui-800 self-start indent-12"
      v-html="logEntry.body"
    />
    <!--    <div class="flex justify-start col-start-2 col-end-auto gap-0.5 mt-2">-->
    <!--      <button class="btn btn-secondary btn-sm">-->
    <!--        <span class="text-lg leading-3 translate-y-px">👍</span>-->
    <!--        4-->
    <!--      </button>-->
    <!--      <button class="btn btn-secondary btn-sm">-->
    <!--        <span class="text-lg leading-3 translate-y-px">💸</span>-->
    <!--        1-->
    <!--      </button>-->
    <!--      <button class="btn btn-borderless btn-sm btn-circle p-0 ml-0.5 mr-1 text-ui-700">-->
    <!--        <span class="material-icons text-xl">insert_emoticon</span>-->
    <!--      </button>-->
    <!--      <button class="btn btn-borderless btn-sm text-ui-900">Reply</button>-->
    <!--    </div>-->
    <XModal v-model="isEditLogEntryOpen" title="Edit Log">
      <div class="flex flex-col gap-4 mt-4">
        <div class="form-input">
          <label class="form-label">Description</label>
          <XEditor v-slot="{ editor }" v-model="logBody">
            <XEditorButton :editor="editor" type="bold" />
            <XEditorButton :editor="editor" type="italic" />
            <XEditorButton :editor="editor" class="ml-auto" type="@" />
          </XEditor>
        </div>
        <div class="flex gap-2 mt-4">
          <button
            class="btn btn-borderless ml-auto"
            @click="isEditLogEntryOpen = false"
          >
            Cancel
          </button>
          <button class="btn btn-primary" @click="saveLogEntry(logEntry)">
            Save
          </button>
        </div>
      </div>
    </XModal>
  </div>
</template>

<script lang="ts" setup>
import { ITask, ILogEntry } from "@/types/lead-types";
import { computed, ref } from "vue";
import XModal from "@/components/gds2/XModal.vue";
import XEditor from "@/components/gds2/XEditor.vue";
import XEditorButton from "@/components/gds2/XEditorButton.vue";
import XPopover from "@/components/gds2/XPopover.vue";
import XPopoverButton from "@/components/gds2/XPopoverButton.vue";
import { useLeadStore } from "@/stores/leadStore";
import { formatStripIdPrefix } from "@/common/formatters";
import XAvatar from "@/components/gds2/XAvatar.vue";


const leadStore = useLeadStore();
const { saveLeadLogEntry, deleteLeadLogEntry } = leadStore;

interface Props {
  logEntry: ILogEntry;
  logBody: ILogEntry["body"];
}

const props = defineProps<Props>();
const emit = defineEmits(["update:logBody"]);

const saveLogEntry = (logEntry: ILogEntry) => {
  saveLeadLogEntry(logEntry);
  // Close modal on successful save (hard-coded for now)
  // Show error in modal if save fails. Why/how would it fail? Dunno
  isEditLogEntryOpen.value = false;
};

const deleteLogEntry = () => {
  deleteLeadLogEntry(props.logEntry);
};

const logBody = computed({
  get() {
    return props.logBody;
  },
  set(value) {
    emit("update:logBody", value);
  }
});

// Datetime display options
const options: Intl.DateTimeFormatOptions = {
  year: "numeric",
  month: "numeric",
  day: "numeric",
  hour: "numeric",
  minute: "numeric",
  second: "numeric",
  hour12: false
};

const createDate = computed(() => {
  const date = new Date(formatStripIdPrefix(props.logEntry.rk));
  return Intl.DateTimeFormat(navigator.language, options).format(date);
});
const isEditLogEntryOpen = ref(false);
const showEllipsis = ref(false);
</script>
