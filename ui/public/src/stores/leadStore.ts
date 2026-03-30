import type {IAjaxResponse} from '@/common/httpService';

import router from '@/router';
import {acceptHMRUpdate, defineStore, storeToRefs} from 'pinia';
import {useToast} from 'vue-toastification';
import type {ILead, LeadState} from '@/types/lead-types';
import leadService from '@/integration/leadService';
import {titleCase} from '@/common/utils';
import {useAuthStore} from '@/stores/auth';
import type {ComputedRef} from 'vue';
import {computed, type Ref, ref, watch} from 'vue';
import {type IWebSocketMessage, useSocketStore} from '@/stores/websocket';
import {blankLead} from '@/types/lead-types';

const toast = useToast();
const wsStore = useSocketStore();

export type LeadStateStats = Record<LeadState, number>;
export type PfaFilter = Record<string, any>;


export interface ILeadStore {
  useMockData: Ref<boolean>;
  health: Ref<string>;
  leadList: Ref<ILead[]>;
  leadDetail: Ref<ILead>;
  filter: Ref<PfaFilter>;
  numPfas: ComputedRef<number>;
  chartPfaStats: ComputedRef<any>;
  chartStatsLabels: ComputedRef<string[]>,
  getHealth: () => Promise<Ref<string> | undefined>,
  leadListLoad: () => void,
  getLeadDetails: (id: string) => void,
  watchLeadAuth: () => void,
  updateLead: (lead: ILead) => void,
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
  const leadList = ref([] as ILead[]);
  const leadDetail = ref(blankLead);
  const filter = ref({});

  const numPfas = computed(() => leadList.value.length);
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
          toast.error('Failed to fetch FLOPS Health');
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
        },
        // {
        //   'id': 'ld_1',
        //   'rk': `fp_${now.toISOString()}`,
        //   state: ['needs-pfa']
        // },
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
        },

      ];
    } else {
      // TODO Use pfaService to get list of PFAs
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
      (ld) => ld.id !== lead.id || ld.rk !== lead.rk
    );
    // if (lead.id === this.invoiceDetail?.id) {
    //   this.invoiceDetail = undefined;
    // }
  }


  return {
    useMockData,
    health,
    leadList,
    leadDetail,
    filter,
    numPfas,
    chartPfaStats,
    chartStatsLabels,
    getHealth,
    leadListLoad,
    getLeadDetails,
    watchLeadAuth,
    updateLead,
    removeLead
  };
});

if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useLeadStore, import.meta.hot))
}

const leadInsertMsg = (msg: IWebSocketMessage) => {
  console.log('lead store got insertInvoice msg', msg);
  const store = useLeadStore();
  store.updateLead(msg.data as ILead);
};

const removeLeadMsg = (msg: IWebSocketMessage) => {
  console.log('lead store got removeInvoice msg', msg);
  const store = useLeadStore();
  store.removeLead(msg.data as ILead);
};

wsStore.subscribeToAction('insertLead', leadInsertMsg);
wsStore.subscribeToAction('removeLead', removeLeadMsg);
// wsStore.subscribeToAction('modifyLead', leadUpdateMsg);

