<template>
  <section
    v-if="loadingDetails"
    class="detail"
  >
    <div>Loading Lead Details...</div>
    <Loader
      class="http-loader"
      type="arcs"
    />
  </section>
  <template v-else>
    <div class="flex items-center mb-2 gap-3 h-10">
      <!--      <router-link-->
      <!--        :to="{name: 'LMHome'}"-->
      <!--        class="btn btn-borderless btn-square"-->
      <!--      >-->
      <!--        <span class="material-icons">arrow_back_ios</span>-->
      <!--      </router-link>-->
      <h2 class="text-3xl font-medium leading-6">
        {{ leadDetail.firstName }} {{ leadDetail.lastName }}
      </h2>
      <StatusTag
        :bg-color="`${LeadStateToColor[leadDetail.state]}`"
        class="lead-tag"
      >
        {{ LeadStateToText[leadDetail.state] }}
      </StatusTag>
      <LeadViewers />
      <!--      <button class="btn btn-sm btn-primary">-->
      <!--        Add Case Query Results-->
      <!--      </button>-->
    </div>
    <TabGroup>
      <TabList class="flex gap-8 border-b border-solid border-ui-300 mb-8">
        <Tab v-slot="{ selected }" as="template">
          <button
            :class="{'tab-underline-selected': selected}"
            class="tab tab-underline"
          >
            Overview
          </button>
        </Tab>
        <Tab v-slot="{ selected }" as="template">
          <button
            :class="{'tab-underline-selected': selected}"
            class="tab tab-underline"
          >
            Tasks
          </button>
        </Tab>
        <Tab v-slot="{ selected }" as="template">
          <button
            :class="{'tab-underline-selected': selected}"
            class="tab tab-underline"
          >
            Logs
          </button>
        </Tab>
        <Tab v-slot="{ selected }" as="template">
          <button
            :class="{'tab-underline-selected': selected}"
            class="tab tab-underline"
          >
            Details
          </button>
        </Tab>
        <Tab v-slot="{ selected }" as="template">
          <button
            :class="{'tab-underline-selected': selected}"
            class="tab tab-underline"
          >
            Figures
          </button>
        </Tab>
        <Tab v-slot="{ selected }" as="template">
          <button
            :class="{'tab-underline-selected': selected}"
            class="tab tab-underline"
          >
            Chat
          </button>
        </Tab>
      </TabList>
      <TabPanels>
        <TabPanel
          class="grid grid-cols-[3fr_minmax(auto,_4fr)_3fr] gap-8 mb-8"
        >
          <div class="flex flex-col gap-8">
            <div class="grid grid-cols-2 gap-4">
              <div
                class="flex flex-col bg-ui-200/50 border border-solid border-ui-300 rounded-lg p-2"
              >
                <h3 class="text-2xl">
                  {{
                    new Intl.NumberFormat("en-US", {
                      style: "currency",
                      currency: "USD",
                      minimumFractionDigits: 0,
                      maximumFractionDigits: 0
                    }).format(leadDetail.loanAmount)
                  }}
                </h3>
                <p class="text-sm text-ui-800">Loan Amount</p>
              </div>
              <div
                class="flex flex-col bg-ui-200/50 border border-solid border-ui-300 rounded-lg p-2"
              >
                <h3 class="text-2xl">$6,000</h3>
                <p class="text-sm text-ui-800">Profit Estimation</p>
              </div>
              <div
                class="flex flex-col bg-ui-200/50 border border-solid border-ui-300 rounded-lg p-2"
              >
                <h3 class="text-2xl">$1.2M</h3>
                <p class="text-sm text-ui-800">Retail Price</p>
              </div>
              <div
                class="flex flex-col bg-ui-200/50 border border-solid border-ui-300 rounded-lg p-2"
              >
                <h3 class="text-2xl">$4,000</h3>
                <p class="text-sm text-ui-800">Current HECM</p>
              </div>
            </div>
            <div class="flex flex-col gap-4">
              <div class="flex flex-col">
                <div class="flex items-center gap-1">
                  <h5 class="text-base font-medium">Address</h5>
                  <button class="btn btn-sm btn-borderless btn-square">
                    <span class="material-icons text-base">content_copy</span>
                  </button>
                </div>
                <p class="text-base text-ui-800">
                  476 Northwood Blvd, Incline
                  Village, NV
                </p>
              </div>
              <div class="flex flex-col">
                <div class="flex items-center gap-1">
                  <h5 class="text-base font-medium">Phone Number</h5>
                  <button class="btn btn-sm btn-borderless btn-square">
                    <span class="material-icons text-base">content_copy</span>
                  </button>
                </div>
                <p class="text-base text-ui-800">456-789-1234</p>
              </div>
              <div class="flex flex-col">
                <div class="flex items-center gap-1">
                  <h5 class="text-base font-medium">Email Address</h5>
                  <button class="btn btn-sm btn-borderless btn-square">
                    <span class="material-icons text-base">content_copy</span>
                  </button>
                </div>
                <p class="text-base text-ui-800">jane.cooper@gmail.com</p>
              </div>
            </div>
          </div>
          <div class="logs">
            <div class="h-10 flex items-center justify-between mb-2">
              <h4 class="text-xl relative">
                Logs <span
                class="shadow text-[0.625rem] text-center font-medium absolute top-0 -right-1/2 leading-[0] px-[0.188rem] py-1.5 bg-ui-200 rounded-lg border border-solid border-ui-300"
              >{{ leadDetail.logs.length }}</span>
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
              <button class="btn btn-borderless btn-square">
                <span class="material-icons">add</span>
              </button>
            </div>
            <Task
              v-for="task in leadDetail.tasks"
              :key="task.id + '#' + task.rk"
              v-model:task-desc="task.desc"
              v-model:task-title="task.title"
              :task="task"
            />
          </div>
        </TabPanel>
        <TabPanel>Tasks</TabPanel>
        <TabPanel>Logs</TabPanel>
        <TabPanel>Details</TabPanel>
        <TabPanel>Figures</TabPanel>
        <TabPanel>Chat</TabPanel>
      </TabPanels>
    </TabGroup>
  </template>
</template>

<script lang="ts" setup>
import Task from "@/components/Task.vue";
import Log from "@/components/Log.vue";
import StatusTag from "@/components/StatusTag.vue";
import Loader from "@/components/Loader.vue";
import { useRouter } from "vue-router";
import {
  computed,
  onBeforeMount,
  onBeforeUnmount,
  onMounted,
  ref,
  watch
} from "vue";
import type { WatchStopHandle } from "vue";
import { useLeadStore } from "@/stores/leadStore";
import { storeToRefs } from "pinia";
import { LeadStateToText, LeadStateToColor } from "@/types/lead-types";
import type { ILead } from "@/types/lead-types";
import XSegmentedControl from "@/components/gds2/XSegmentedControl.vue";
import XEditor from "@/components/gds2/XEditor.vue";
import XEditorButton from "@/components/gds2/XEditorButton.vue";
import LeadViewers from "@/views/leadm/LeadViewers.vue";
import { Tab, TabGroup, TabList, TabPanel, TabPanels } from "@headlessui/vue";


const leadStore = useLeadStore();
const { leadDetail } = storeToRefs(leadStore);

// Props
const props = defineProps({
  id: { type: String, default: "" }
});
const router = useRouter();
const loadingDetails = ref(false);
let stopwatch: WatchStopHandle | undefined = undefined;

onMounted(() => {
  window.scrollTo(0, 0);
});

onBeforeMount(async () => {
  // If the leadDetail in the store is blank, this is a direct link.
  // So, set loading to true while we fetch the details. Otherwise, fetch the
  // rest of the details silently without showing spinner.
  if (leadDetail.value.firstName == "") {
    loadingDetails.value = true;
  }
  console.log(`id of path ${router.currentRoute.value.params.id}`);
  console.log(`props id ${props.id}`);
  leadStore.watchLead(props.id, "add");
  // Load the Lead Details
  await leadStore.getLeadDetails(props.id);
  loadingDetails.value = false;
  stopwatch = watch<ILead>(leadDetail, (lead) => {
    console.log("watch lead detail ", { lead });
    if (!lead) {
      return router.push("/leadm");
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
  leadStore.watchLead(leadStore.leadDetail.id, "delete");
  // leadStore.clearInvoiceDetails();
  // if (chatWin) {
  //   winStore.closeWindow(chatWin.id);
  // }
});

const selectedLogSegment = ref("latest");
const editorText = ref("");
const editorBtnIsDisabled = ref(true);

watch(editorText, () => {
  editorBtnIsDisabled.value = editorText.value.replace(/<\/?[^>]+(>|$)/g, "").replace(/\s/g, "").length === 0;
});

// Sort the LogEntry list
// const logList = computed({
//   get() {
//     return leadDetail.logs.sort((a, b) => a.rk - b.rk);
//   },
//   set(value) {
//     // do nothing
//     return;
//   }
// });
const createLogEntry = () => {
  leadStore.addLogEntry(leadStore.leadDetail, editorText.value);
  editorText.value = "";
};
</script>
