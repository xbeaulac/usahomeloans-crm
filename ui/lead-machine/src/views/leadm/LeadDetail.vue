<template>
  <!--  <section-->
  <!--    v-if="loadingDetails"-->
  <!--    class="detail"-->
  <!--  >-->
  <!--    <div>Loading Lead Details...</div>-->
  <!--    <Loader-->
  <!--      class="http-loader"-->
  <!--      type="arcs"-->
  <!--    />-->
  <!--  </section>-->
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
    <LeadViewers />
    <StatusTag
      :bg-color="`${LeadStateToColor[leadDetail.state]}`"
      class="lead-tag"
    >
      {{ LeadStateToText[leadDetail.state] }}
    </StatusTag>
    <!--      <button class="btn btn-sm btn-primary">-->
    <!--        Add Case Query Results-->
    <!--      </button>-->
  </div>
  <div class="flex gap-8 border-b border-solid border-ui-300 mt-4 mb-8">
    <router-link
      :to="{name: 'LeadDetailOverview'}"
      class="tab tab-underline"
    >
      Overview
    </router-link>
    <router-link
      :to="{name: 'LeadDetailTasks'}"
      class="tab tab-underline"
    >
      Tasks
    </router-link>
    <router-link
      :to="{name: 'LeadDetailLogs'}"
      class="tab tab-underline"
    >
      Logs
    </router-link>
    <router-link
      :to="{name: 'LeadDetailDetails'}"
      class="tab tab-underline"
    >
      Details
    </router-link>
    <router-link
      :to="{name: 'LeadDetailFigures'}"
      class="tab tab-underline"
    >
      Figures
    </router-link>
    <router-link
      :to="{name: 'LeadDetailChat'}"
      class="tab tab-underline"
    >
      Chat
    </router-link>
  </div>
  <router-view />
</template>

<script lang="ts" setup>
import StatusTag from '@/components/StatusTag.vue';
import {onMounted} from 'vue';
import {useLeadStore} from '@/stores/leadStore';
import {storeToRefs} from 'pinia';
import {LeadStateToText, LeadStateToColor} from '@/types/lead-types';
import LeadViewers from '@/views/leadm/LeadViewers.vue';

// Props
defineProps({
  id: {type: String, default: ''}
});

const leadStore = useLeadStore();
const {leadDetail} = storeToRefs(leadStore);

onMounted(() => {
  window.scrollTo(0, 0);
});

</script>
