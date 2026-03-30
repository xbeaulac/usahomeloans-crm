import { acceptHMRUpdate, defineStore, storeToRefs } from 'pinia';

export interface IModal {
  id: string;
  show: boolean;
}

export type Modals = IModal[];

export interface IModalStore {
  windows: Modals;
}

export const useModalStore = defineStore({
  id: 'modal_man',
  state: (): IModalStore => {
    return {
      windows: []
    };
  },
  getters: {
    modalById(store) {
      return (id: string) => store.windows.find((win) => win.id === id);
    }
  },
  actions: {
    addModal(id: string, show: boolean = false): IModal {
      // console.log('addModal', id);
      const win: IModal = {
        id,
        show
      };
      this.windows.push(win);
      return <IModal>this.getModal(id);
    },
    getModal(id: string): IModal | undefined {
      return this.windows.find((win) => win.id === id);
    },
    showModal(id: string): void {
      // console.log('show modal', id);
      const win = this.getModal(id);
      if (!win) return;
      win.show = true;
    },
    hideModal(id: string): void {
      // console.log('hideModal', id);
      const win = this.getModal(id);
      if (!win) return;
      win.show = false;
    },
    toggleModal(id: string): void {
      const win = this.getModal(id);
      if (!win) return;
      win.show = !win.show;
    }
  }
});
if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useModalStore, import.meta.hot))
}
