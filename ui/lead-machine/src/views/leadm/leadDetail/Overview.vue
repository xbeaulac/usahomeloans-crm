<template>
  <div class="grid grid-cols-[3fr_minmax(auto,_4fr)_3fr] gap-8 mb-8">
    <div class="flex flex-col gap-8">
      <div class="grid grid-cols-2 gap-4">
        <div
          class="flex flex-col bg-ui-200/50 border border-solid border-ui-300 rounded-lg p-2"
        >
          <h3 class="text-2xl">{{ leadDetail.income }}</h3>
          <p class="text-sm text-ui-800">Income</p>
        </div>
        <div
          class="flex flex-col bg-ui-200/50 border border-solid border-ui-300 rounded-lg p-2"
        >
          <h3 class="text-2xl">{{ leadDetail.age }}</h3>
          <p class="text-sm text-ui-800">Age</p>
        </div>
        <div
          class="flex flex-col bg-ui-200/50 border border-solid border-ui-300 rounded-lg p-2"
        >
          <h3 class="text-2xl">
            {{
              formatMoney(leadDetail.loanAmount)
            }}
          </h3>
          <p class="text-sm text-ui-800">Loan Amount</p>
        </div>
        <div
          class="flex flex-col bg-ui-200/50 border border-solid border-ui-300 rounded-lg p-2"
        >
          <h3 class="text-2xl">
            {{
              leadDetail.mortgages?.[0]?.salePrice ? formatMoney(leadDetail.mortgages?.[0]?.salePrice) : "unknown"
            }}
          </h3>
          <p class="text-sm text-ui-800">Sale Price</p>
        </div>
      </div>
      <div class="flex flex-col gap-4">
        <div class="flex flex-col">
          <div class="flex items-center gap-1">
            <h5 class="text-base font-medium">Property Address</h5>
            <button class="btn btn-sm btn-borderless btn-square">
              <span class="material-icons text-base">content_copy</span>
            </button>
          </div>
          <p class="text-base text-ui-800">
            APN: {{ leadDetail.addr?.apn }}
          </p>
          <p class="text-base text-ui-800">
            County: {{ leadDetail.addr?.county }}
          </p>
          <p class="text-base text-ui-800">
            {{ leadDetail.addr?.street1 }}
          </p>
          <p class="text-base text-ui-800">
            {{ leadDetail.addr?.street2 }}
          </p>
          <p class="text-base text-ui-800">
            {{ leadDetail.addr?.city }}, {{ leadDetail.addr?.state }}
            {{ leadDetail.addr?.zipcode }}
          </p>
        </div>
        <div v-if="leadDetail.mailAddr" class="flex flex-col">
          <div class="flex items-center gap-1">
            <h5 class="text-base font-medium">Mailing Address</h5>
            <button class="btn btn-sm btn-borderless btn-square">
              <span class="material-icons text-base">content_copy</span>
            </button>
          </div>
          <p class="text-base text-ui-800">
            {{ leadDetail.mailAddr?.street1 }}
          </p>
          <p class="text-base text-ui-800">
            {{ leadDetail.mailAddr?.street2 }}
          </p>
          <p class="text-base text-ui-800">
            {{ leadDetail.mailAddr?.city }},
            {{ leadDetail.mailAddr?.state }}
            {{ leadDetail.mailAddr?.zipcode }}
          </p>
        </div>
        <div class="flex flex-col">
          <div class="flex items-center gap-1">
            <h5 class="text-base font-medium">Phone Number</h5>
            <button class="btn btn-sm btn-borderless btn-square">
              <span class="material-icons text-base">content_copy</span>
            </button>
          </div>
          <p class="text-base text-ui-800">{{ leadDetail.phone }}</p>
        </div>
        <div class="flex flex-col">
          <div class="flex items-center gap-1">
            <h5 class="text-base font-medium">Email Address</h5>
            <button class="btn btn-sm btn-borderless btn-square">
              <span class="material-icons text-base">content_copy</span>
            </button>
          </div>
          <p class="text-base text-ui-800">{{ leadDetail.email }}</p>
        </div>
      </div>
    </div>
    <div class="logs">
      <div class="h-10 flex items-center justify-between mb-2">
        <h4 class="text-xl relative">
          Logs <span
            class="shadow text-[0.625rem] text-center font-medium absolute top-0 -right-1/2 leading-[0] px-[0.188rem] py-1.5 bg-ui-200 rounded-lg border border-solid border-ui-300"
          >{{ leadDetail.logs?.length }}</span>
        </h4>
        <XSegmentedControl
          v-model="selectedLogSegment"
          :segments="['latest', 'popular']" class="segmented-control-sm"
          name="logs"
        />
      </div>
      <XEditor v-slot="{ editor }" v-model="editorText" class="mb-6">
        <XEditorButton :editor="editor" type="bold" />
        <XEditorButton :editor="editor" type="italic" />
        <XEditorButton :editor="editor" class="ml-auto mr-1" type="@" />
        <button
          :disabled="editorBtnIsDisabled" class="btn btn-primary"
          @click="createLogEntry"
        >
          Add
        </button>
      </XEditor>
      <Log
        v-for="logEntry in leadDetail.logs"
        :key="logEntry.id + '#' + logEntry.rk"
        v-model:log-body="logEntry.body"
        :log-entry="logEntry"
      />
    </div>
    <div class="tasks">
      <div class="h-10 flex items-center justify-between mb-2">
        <h4 class="text-xl">Tasks</h4>
        <button
          class="btn btn-borderless btn-square"
          @click="isAddTaskOpen = true"
        >
          <span class="material-icons">add</span>
        </button>
      </div>
      <Task
        v-for="(task, i) in leadDetail.tasks"
        :key="task.id + '#' + task.rk"
        :index="i"
        type="card"
      />
    </div>
  </div>

  <XModal v-model="isAddTaskOpen">
    <TaskNew v-model="isAddTaskOpen" />
  </XModal>
</template>

<script lang="ts" setup>

import XEditorButton from '@/components/gds2/XEditorButton.vue';
import XEditor from '@/components/gds2/XEditor.vue';
import XSegmentedControl from '@/components/gds2/XSegmentedControl.vue';
import Log from '@/components/Log.vue';
import Task from '@/components/Task.vue';
import {
  onBeforeMount,
  onBeforeUnmount,
  ref,
  watch,
  WatchStopHandle
} from 'vue';
import {ILead} from '@/types/lead-types';
import {useRouter} from 'vue-router';
import {useLeadStore} from '@/stores/leadStore';
import {storeToRefs} from 'pinia';
import XModal from '@/components/gds2/XModal.vue';
import TaskNew from '@/views/leadm/TaskNew.vue';
import {formatMoney} from '@/common/formatters';

const props = defineProps({
  id: {type: String, default: ''}
});

const leadStore = useLeadStore();
const {leadDetail} = storeToRefs(leadStore);

const isAddTaskOpen = ref(false);

const router = useRouter();
const loadingDetails = ref(false);
let stopwatch: WatchStopHandle | undefined = undefined;

onBeforeMount(async () => {
  // If the leadDetail in the store is blank, this is a direct link.
  // So, set loading to true while we fetch the details. Otherwise, fetch the
  // rest of the details silently without showing spinner.
  if (leadDetail.value.firstName == '') {
    loadingDetails.value = true;
  }
  console.log(`id of path ${router.currentRoute.value.params.id}`);
  console.log(`props id ${props.id}`);
  leadStore.watchLead(props.id, 'add');
  // Load the Lead Details
  await leadStore.getLeadDetails(props.id);
  loadingDetails.value = false;
  stopwatch = watch<ILead>(leadDetail, (lead) => {
    console.log('watch lead detail ', {lead});
    if (!lead) {
      return router.push('/leadm');
    }
  });

});

onBeforeUnmount(() => {
  if (stopwatch) {
    stopwatch();
  }
  if (!leadStore.leadDetail) {
    return;
  }
  leadStore.watchLead(leadStore.leadDetail.id, 'delete');
});

const createLogEntry = () => {
  leadStore.addLogEntry(leadStore.leadDetail, editorText.value);
  editorText.value = '';
};

const selectedLogSegment = ref('latest');
const editorText = ref('');
const editorBtnIsDisabled = ref(true);

watch(editorText, () => {
  editorBtnIsDisabled.value = editorText.value.replace(/<\/?[^>]+(>|$)/g, '').replace(/\s/g, '').length === 0;
});
</script>
