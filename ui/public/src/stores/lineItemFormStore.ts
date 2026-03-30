import { acceptHMRUpdate, defineStore } from 'pinia';
import type {InvLineItemDto} from '@/types/general';
import {clone} from 'underscore';

interface ILineItemStore {
  changed: boolean;
  formItem: InvLineItemDto | undefined;
}

const isEmpty = (value: any) => value == null || value === '';

export const useLineItemFormStore = defineStore('lineItemForm', {
  state: (): ILineItemStore => ({
    changed: false,
    formItem: undefined,
  }),
  getters: {
    lotValue: (state) => {
      if (state.formItem) {
        if (state.changed) {
          return isEmpty(state.formItem.unitPrice) ||
          isEmpty(state.formItem.qty)
            ? null
            : state.formItem.unitPrice * state.formItem.qty;
        } else {
          return state.formItem.lineTot;
        }
      }
    },
    itemValue(): InvLineItemDto | undefined {
      if (this.formItem) {
        const copy: InvLineItemDto = JSON.parse(JSON.stringify(this.formItem));
        const calculatedLot = this.lotValue;
        copy.lineTot = calculatedLot as any;
        return copy;
      }
    },
  },
  actions: {
    setItem(itemData: InvLineItemDto) {
      this.formItem = clone(itemData);
    },
    formChanged() {
      this.changed = true;
    },
  },
});
if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useLineItemFormStore, import.meta.hot))
}
