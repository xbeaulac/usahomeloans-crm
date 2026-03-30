import type {IAjaxResponse} from '@/common/httpService';

import router from '@/router';
import {acceptHMRUpdate, defineStore, storeToRefs} from 'pinia';
import type {
  ILead,
  ILeadViewerMsg,
  ILogEntry,
  ITask,
  LeadState
} from '@/types/lead-types';
import {blankLead} from '@/types/lead-types';
import leadService from '@/integration/leadService';
import {titleCase} from '@/common/utils';
import {useAuthStore} from '@/stores/auth';
import type {ComputedRef} from 'vue';
import {computed, type Ref, ref, watch} from 'vue';
import {type IWebSocketMessage, useSocketStore} from '@/stores/websocket';

const wsStore = useSocketStore();

export type LeadStateStats = Record<LeadState, number>;
export type PfaFilter = Record<string, any>;


export interface ILeadStore {
  useMockData: Ref<boolean>;
  health: Ref<string>;
  leadList: Ref<ILead[]>;
  filteredLeadList: Ref<ILead[]>;
  leadDetail: Ref<ILead>;
  filter: Ref<((value: ILead, index: number, array: ILead[]) => boolean) | null>;
  filterPreferences: Ref<{ [key: string]: any }>
  numLeads: ComputedRef<number>;
  numFilteredLeads: ComputedRef<number>;
  chartPfaStats: ComputedRef<any>;
  chartStatsLabels: ComputedRef<string[]>,
  getHealth: () => Promise<Ref<string> | undefined>,
  leadListLoad: () => void,
  getLeadDetails: (id: string) => void,
  watchLead: (leadId: string, op: string) => void,
  updateViewers: (msg: ILeadViewerMsg) => void,
  updateLogEntry: (msg: ILogEntry) => void,
  resetLeadDetails: (id?: string) => void,
  uniqueViewerNames: ComputedRef<string[]>,
  watchLeadAuth: () => void,
  updateLead: (lead: ILead) => void,
  addLogEntry: (lead: ILead, body: string) => void,
  saveTask: (task: ITask) => void,
  saveLeadLogEntry: (logEntry: ILogEntry) => void,
  deleteLeadLogEntry: (logEntry: ILogEntry) => void,
  removeLead: (lead: ILead) => void
}

const emptyStats: LeadStateStats = {
  unconfirmed: 0,
  assigned: 0,
  new: 0,
  'in-progress': 0,
  rejected: 0,
  approved: 0
};

export const useLeadStore = defineStore('lead', (): ILeadStore => {
  const useMockData = ref(false);
  const health = ref('waiting');
  const filter: Ref<((value: ILead, index: number, array: ILead[]) => boolean) | null> = ref(null);
  const leadList = ref([] as ILead[]);
  const filteredLeadList = ref([] as ILead[]);
  const filterPreferences = ref({});
  const leadDetail = ref(blankLead as ILead);

  const numLeads = computed(() => leadList.value.length);
  const numFilteredLeads = computed(() => filteredLeadList.value.length);
  const chartPfaStats = computed(() => {
    const stats = leadList.value.reduce(
      (a: LeadStateStats, i: ILead) => {
        a[i.state]++;
        return a;
      },
      {...emptyStats}
    );
    return Object.values(stats);
  });

  const chartStatsLabels = computed(() => {
    return Object.entries(chartPfaStats.value).map(
      ([k, v]) => `${titleCase(k, '-')} ${v}`
    );
  });

  const uniqueViewerNames = computed(() => {
    if (!leadDetail.value.viewers || leadDetail.value.viewers.length == 0) {
      return [];
    }
    return Array.from(
      new Set<string>(leadDetail.value.viewers.map((v) => v.viewerName))
    );
  });

  function watchLeadAuth() {
    const authStore = useAuthStore();
    const {isAuthenticated} = storeToRefs(authStore);
    watch(
      isAuthenticated,
      (authenticated: boolean) => {
        if (authenticated) {
          console.log('watchLeadAuth loading lead list');
          leadListLoad();
          return;
        }
      },
      {immediate: true}
    );
  }

  async function getHealth() {
    return leadService
      .health()
      .then((data: IAjaxResponse<any>) => {
        if (!data.data) {
          console.error(
            'Failed to fetch FLOPS Health',
            data.message || 'Error',
            data
          );
          router.push({name: 'FlightLegs'});
          return;
        }
        health.value = data.data as any;
        console.log('health: ', health.value);
        return health;
      });
  }

  function leadListLoad() {
    if (useMockData.value) {
      const now: Date = new Date();
      leadList.value = [
        {
          'id': 'ld_1',
          'rk': `ld_${now.toISOString()}`,
          state: 'new',
          loanAmount: 100000,
          'firstName': 'Xander',
          'lastName': 'Beaulac',
          email: 'nobody@nobody.com',
          phone: '444-4242',
          'createDt': now.toISOString(),
          'version': 1,
          tasks: [],
          logs: [],
          viewers: []
        },
        {
          'id': 'ld_2',
          'rk': `ld_${now.toISOString()}`,
          state: 'new',
          loanAmount: 100000,
          'firstName': 'Chad',
          'lastName': 'Beaulac',
          email: 'nobody@nobody.com',
          phone: '444-4242',
          'createDt': now.toISOString(),
          'version': 1,
          tasks: [],
          logs: [],
          viewers: []
        },
        {
          'id': 'ld_3',
          'rk': `ld_${now.toISOString()}`,
          state: 'in-progress',
          loanAmount: 100000,
          'firstName': 'John',
          'lastName': 'Klein',
          email: 'nobody@nobody.com',
          phone: '444-4242',
          'createDt': now.toISOString(),
          'version': 1,
          tasks: [],
          logs: [],
          viewers: []
        },
        {
          'id': 'ld_4',
          'rk': `ld_${now.toISOString()}`,
          state: 'approved',
          loanAmount: 100000,
          'firstName': 'Eye',
          'lastName': 'Dunno',
          email: 'nobody@nobody.com',
          phone: '444-4242',
          'createDt': now.toISOString(),
          'version': 1,
          tasks: [],
          logs: [],
          viewers: []
        }

      ];
    } else {
      // TODO get list of leads
      leadService.getLeadList().then((data: IAjaxResponse<ILead[]>) => {
        if (!data.data) {
          console.error(
            'Cannot get Lead data',
            data.message || 'Error',
            data
          );
          return;
        }
        leadList.value = data.data;
        watch([filter, numLeads], () => {
          filteredLeadList.value = leadList.value.filter(filter.value || (lead => lead));
        }, {immediate: true});
      });
    }
  }

  async function getLeadDetails(id: string) {
    // Get lead details for id
    return leadService.getLeadDetails(id).then((data: IAjaxResponse<ILead>) => {
      if (!data.data) {
        console.error(
          'Cannot get Lead data',
          data.message || 'Error',
          data
        );
        return;
      }
      leadDetail.value = data.data;
      return;
    });
  }

  function watchLead(leadId: string, op: string) {
    const authStore = useAuthStore();
    wsStore.sendMessage({
      action: 'viewerLead',
      status: true,
      data: {
        op,
        viewerName: authStore.user?.name || authStore.user?.nickname,
        id: leadId
      } as ILeadViewerMsg
    });
  }

  function updateViewers(msg: ILeadViewerMsg) {
    if (leadDetail.value.id !== msg.id) {
      return;
    }
    if (!leadDetail.value.viewers) {
      leadDetail.value.viewers = [];
    }
    const v = leadDetail.value.viewers.find(
      (v) => v.viewerName === msg.viewerName
    );
    // If this is a remove viewer operation, find the viewer and remove them
    if (v && msg.op === 'delete') {
      const i = leadDetail.value.viewers.indexOf(v);
      leadDetail.value.viewers.splice(i, 1);
      return;
    }
    // If the viewer wasn't found in the leadDetail, add them
    if (!v) {
      leadDetail.value.viewers.push({
        principalId: msg.principalId,
        connectionId: msg.connectionId,
        viewerName: msg.viewerName
      });
    } else {
      // Viewer was found, update it
      const i = leadDetail.value.viewers.indexOf(v);
      leadDetail.value.viewers.splice(i, 1, {
        principalId: msg.principalId,
        connectionId: msg.connectionId,
        viewerName: msg.viewerName
      });
    }
  }

  function updateLogEntry(msg: ILogEntry) {
    if (leadDetail.value.id !== msg.id) {
      return;
    }
    if (!leadDetail.value.logs) {
      leadDetail.value.logs = [];
    }
    const v = leadDetail.value.logs.find(
      (v) => v.rk === msg.rk
    );
    // If this is a remove viewer operation, find the viewer and remove them
    if (v && msg.op === 'delete') {
      const i = leadDetail.value.logs.indexOf(v);
      leadDetail.value.logs.splice(i, 1);
      return;
    }
    // If the viewer wasn't found in the leadDetail, add them
    if (!v) {
      leadDetail.value.logs.push(msg);
    } else {
      // Log was found, update it
      const i = leadDetail.value.logs.indexOf(v);
      leadDetail.value.logs.splice(i, 1, msg);
    }
    leadDetail.value.logs.sort((a, b) => (a.rk > b.rk) ? -1 : ((b.rk > a.rk) ? 1 : 0));
  }

  function resetLeadDetails(lid?: string) {
    // reset lead details
    if (lid) {
      const idx = leadList.value.findIndex((lead) => lead.id === lid);
      if (idx != -1) {
        leadDetail.value = leadList.value[idx];
      } else {
        leadDetail.value = blankLead;
      }
    }
  }

  // Add a LogEntry to a Lead
  async function addLogEntry(lead: ILead, body: string) {
    console.log('adding log entry');
    const authStore = useAuthStore();
    let userName = authStore.user?.name;
    if (!userName) {
      userName = 'Unknown';
    }
    const response = await leadService.addLogEntry(lead, body, 'userid', userName);
    return response.data as ILogEntry | null;
  }

  async function saveTask(task: ITask) {
    console.log('updating Lead Task!');
    const response = await leadService.saveTask(task);
    if (response.status) {
      const updatedTask = response.data as ITask;
      // this.updateCommentFromEvent(updatedComment);
      return updatedTask;
    }
    return null;
  }

  async function saveLeadLogEntry(logEntry: ILogEntry) {
    console.log('updating Lead log!');
    const response = await leadService.saveLogEntry(logEntry);
    if (response.status) {
      const updatedLog = response.data as ILogEntry;
      return updatedLog;
    }
    return null;
  }

  async function deleteLeadLogEntry(logEntry: ILogEntry) {
    console.log('deleting Lead log entry');
    const response = await leadService.deleteLogEntry(logEntry);
    // if (response.status) {
    //   const updatedLog = response.data as ILogEntry;
    //   return updatedLog;
    // }
    return null;
  }

  function updateLead(lead: ILead) {
    if (!lead.rk.startsWith('ld_')) {
      console.warn('got lead update with rk != ld_');
      return;
    }
    const idx = leadList.value.findIndex((item) => item.id === lead.id);
    if (idx !== -1) {
      console.log('replace');
      // if (lead.id === invoiceDetail?.id) {
      //   let lineItems = invoiceDetail.lineItems;
      //   let viewers = invoiceDetail.viewers;
      //   if (lead.lineItems?.length) {
      //     lineItems = lead.lineItems;
      //   }
      //   if (lead.viewers?.length) {
      //     viewers = lead.viewers;
      //   }
      //   invoiceDetail = {
      //     ...lead,
      //     lineItems: [...lineItems],
      //     viewers: [...viewers],
      //   };
      // }
      leadList.value[idx] = lead;
      // leadList.value = [...leadList.value];
      // if (invoiceSfn && invoiceSfn.id === lead.id) {
      //   getSfnInfo(lead.id);
      // }
    } else {
      console.log('append');
      leadList.value.push(lead);
    }
  }

  function removeLead(lead: ILead) {
    leadList.value = leadList.value.filter(
      (ld) => ld.id !== lead.id
    );
    // if (lead.id === this.invoiceDetail?.id) {
    //   this.invoiceDetail = undefined;
    // }
  }

  return {
    useMockData,
    health,
    leadList,
    filteredLeadList,
    leadDetail,
    filter,
    filterPreferences,
    numLeads,
    numFilteredLeads,
    chartPfaStats,
    chartStatsLabels,
    getHealth,
    leadListLoad,
    getLeadDetails,
    watchLead,
    updateViewers,
    updateLogEntry,
    resetLeadDetails,
    uniqueViewerNames,
    watchLeadAuth,
    updateLead,
    saveTask,
    saveLeadLogEntry,
    addLogEntry,
    deleteLeadLogEntry,
    removeLead
  };
});

if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useLeadStore, import.meta.hot));
}

const leadInsertMsg = (msg: IWebSocketMessage) => {
  console.log('lead store got insertLead msg', msg);
  const store = useLeadStore();
  store.updateLead(msg.data as ILead);
};

const removeLeadMsg = (msg: IWebSocketMessage) => {
  console.log('lead store got removeLead msg', msg);
  const store = useLeadStore();
  store.removeLead(msg.data as ILead);
};

const leadViewerMsg = (msg: IWebSocketMessage) => {
  console.log('lead store got leadViewerMsg msg', msg);
  const store = useLeadStore();
  store.updateViewers(msg.data as ILeadViewerMsg);
};

const logUpdateMsg = (msg: IWebSocketMessage) => {
  console.log('lead store got leadViewerMsg msg', msg);
  const store = useLeadStore();
  store.updateLogEntry(msg.data as ILogEntry);
};


wsStore.subscribeToAction('insertLead', leadInsertMsg);
wsStore.subscribeToAction('removeLead', removeLeadMsg);
wsStore.subscribeToAction('viewerLead', leadViewerMsg);
wsStore.subscribeToAction('logUpdate', logUpdateMsg);
// wsStore.subscribeToAction('modifyLead', leadUpdateMsg);

