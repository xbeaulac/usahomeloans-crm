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
    <XFlex align-cross="center" m="s8" gap="0.4rem">
      <XButton
        :to="{name: 'LMHome'}"
        icon="arrow_back_ios"
        size="large"
        type="borderless"
      />
      <X type="h2">{{ leadDetail.firstName }} {{ leadDetail.lastName }}</X>
      <StatusTag
        class="lead-tag"
        :text="`${LeadStateToText[leadDetail.state]}`"
        :bgcolor="`${LeadStateToColor[leadDetail.state]}`"
      />
      <button
        class="transition"
        :class="`btn btn-sm btn-primary`"
        @click="modalStore.showModal('addLeadCaseQueryResult')"
      >
        Add Case Query Results
      </button>

    </XFlex>
    <XGrid columns="3fr minmax(auto, 4fr) 3fr" gap="4.8rem" m-h="s8" m-b="s8">
      <XFlex direction="column" gap="4.8rem">
        <XGrid :columns="2" gap="1.6rem">
          <XFlex direction="column" class="stat" p="s2">
            <X type="h3">
              {{
                new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: 'USD',
                  minimumFractionDigits: 0,
                  maximumFractionDigits: 0,
                }).format(leadDetail.loanAmount)
              }}
            </X>
            <X type="p3" color="secondary">Loan Amount</X>
          </XFlex>
          <XFlex direction="column" class="stat" p="s2">
            <X type="h3">$6,000</X>
            <X type="p3" color="secondary">Profit Estimation</X>
          </XFlex>
          <XFlex direction="column" class="stat" p="s2">
            <X type="h3">$1.2M</X>
            <X type="p3" color="secondary">Retail Price</X>
          </XFlex>
          <XFlex direction="column" class="stat" p="s2">
            <X type="h3">$4,000</X>
            <X type="p3" color="secondary">Current HECM</X>
          </XFlex>
        </XGrid>
        <XFlex direction="column" gap="1.6rem">
          <XFlex direction="column">
            <XFlex align-cross="center" gap="0.4rem">
              <X type="h5" bold>Address</X>
              <XButton icon="content_copy" size="small" type="borderless" />
            </XFlex>
            <X>476 Northwood Blvd, Incline Village, NV</X>
          </XFlex>
          <XFlex direction="column">
            <XFlex align-cross="center" gap="0.4rem">
              <X type="h5" bold>Phone Number</X>
              <XButton icon="content_copy" size="small" type="borderless" />
            </XFlex>
            <X>456-789-1234</X>
          </XFlex>
          <XFlex direction="column">
            <XFlex align-cross="center" gap="0.4rem">
              <X type="h5" bold>Email Address</X>
              <XButton icon="content_copy" size="small" type="borderless" />
            </XFlex>
            <X>jane.cooper@gmail.com</X>
          </XFlex>
        </XFlex>
        <div class="details">
          <X type="h4" m-b="s2" bold>
            Details
          </X>
          <ul>
            <li class="p2">
              Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do
              eiusmod tempor incididunt ut labore et dolore magna aliqua.
            </li>
            <li class="p2">
              Penatibus et magnis dis parturient montes nascetur ridiculus mus.
            </li>
            <li class="p2">
              Imperdiet proin fermentum leo vel orci porta.
            </li>
            <li class="p2">
              Laoreet suspendisse interdum consectetur libero id faucibus nisl
              tincidunt eget.
            </li>
          </ul>
        </div>
      </XFlex>
      <div class="notes">
        <!--        <X type="h4" m-b="s2" bold>-->
        <!--          Notes-->
        <!--        </X>-->
        <!--        <div>-->
        <!--          <XInput-->
        <!--            mode="editor"-->
        <!--          />-->
        <!--        </div>-->
        <X type="h4" m-b="s2" bold>
          Logs
        </X>
        <div class="logs">
          <Log
            v-for="n in 8"
            :key="n"
          />
        </div>
      </div>
      <div class="tasks">
        <XFlex align-cross="center" align-main="space-between">
          <X type="h4" bold>
            Tasks
          </X>
          <XButton
            icon="add"
            type="borderless"
            @click="modalStore.showModal('taskAdd')"
          />
        </XFlex>
        <Task
          v-for="n in 10"
          :key="n"
          :task-num="n"
        />
      </div>
    </XGrid>
  </template>

  <vue-final-modal
    v-if="taskAddModal"
    v-model="taskAddModal.show"
    classes="modal"
    content-class="modal-content"
  >
    <TaskAdd />
  </vue-final-modal>
  <vue-final-modal
    v-if="addLeadCaseQueryResultModal"
    v-model="addLeadCaseQueryResultModal.show"
    classes="modal"
    content-class="modal-content"
  >
    <AddCaseQueryResultsToLead />
  </vue-final-modal>
</template>

<script lang="ts"
        setup
>
import XButton from '@/components/gds/elements/XButton.vue';
import XFlex from '@/components/gds/elements/XFlex.vue';
import XGrid from '@/components/gds/elements/XGrid.vue';
import X from '@/components/gds/elements/X.vue';
import Task from '@/components/elements/Task.vue';
import {IModal, useModalStore} from '@/stores/modal';
import TaskAdd from '@/views/TaskAdd.vue';
import AddCaseQueryResultsToLead from '@/views/leadm/AddCaseQueryResultsToLead.vue';
import Log from '@/components/elements/Log.vue';
import XInput from '@/components/elements/XInput.vue';
import StatusTag from '@/components/elements/StatusTag.vue';
import Loader from '@/components/Loader.vue';
import {useRouter} from 'vue-router';
import {onBeforeMount, onMounted, ref} from 'vue';
import {useLeadStore} from '@/stores/leadStore';
import {storeToRefs} from 'pinia';
import {LeadStateToText, LeadStateToColor} from '@/types/lead-types';

const leadStore = useLeadStore();
const {leadDetail} = storeToRefs(leadStore);

// Props
const props = defineProps({
  id: {type: String, default: ''},
});
const modalStore = useModalStore();
const router = useRouter();
const showAddTask = ref(false);
const taskAddModal: IModal = modalStore.addModal('taskAdd');
const addLeadCaseQueryResultModal: IModal = modalStore.addModal('addLeadCaseQueryResult');

const loadingDetails = ref(false);

onMounted(() => {
  window.scrollTo(0, 0);
});

onBeforeMount(async () => {
  // If the leadDetail in the store is blank, this is a direct link.
  // So, set loading to true while we fetch the details. Otherwise, fetch the
  // rest of the details silently without showing spinner.
  if (leadDetail.value.firstName == '') {
    loadingDetails.value = true;
  }
  console.log(`id of path ${router.currentRoute.value.params.id}`);
  console.log(`props id ${props.id}`);
  // Load the Lead Details
  await leadStore.getLeadDetails(props.id);
  loadingDetails.value = false;
});

</script>


<style lang="scss" scoped>
main {
  display: grid;
  grid-template-columns: 3fr minmax(auto, 4fr) 3fr;
  gap: var(--s16);
}

.stats {
  margin-bottom: var(--s16);
  display: grid;
  grid-template-rows: 1fr 1fr;
  grid-template-columns: 1fr 1fr;
  gap: var(--s4);
}

.stat {
  background-color: var(--ui-bg-primary);
  box-shadow: var(--shadow2);
  border-radius: var(--radius);
}

.lead-tag {
  margin: var(--s) var(--s) 0 0;
  align-self: flex-start;
}

.copy-btn {
  padding: 0;
  height: fit-content;
  width: fit-content;
}

.copy-btn:hover:enabled {
  background-color: inherit;
}


.contacts {
  margin-bottom: var(--s16);

  .contact {
    margin-bottom: var(--s4);

    .contact-header {
      display: flex;
      align-items: center;

      .icon {
        padding: 0 var(--s2);
      }
    }
  }
}

.text-lg {
  line-height: 120%;
  margin-bottom: var(--s3);
}

.tasks, .notes, .logs {
  display: flex;
  flex-direction: column;
  gap: var(--s4);
}

.tasks-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--s3);

  .text-lg {
    margin-bottom: 0;
  }

  .icon {
    padding: 0;
  }
}


</style>
