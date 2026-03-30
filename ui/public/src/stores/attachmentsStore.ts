import { acceptHMRUpdate, defineStore } from 'pinia';
import type {IWebSocketMessage} from '@/stores/websocket';
import {useSocketStore} from '@/stores/websocket';
import type {IAttachment, UploadableFile} from '@/types/general';
import attachmentService from '@/integration/attachmentService';

interface AttachmentsStore {
  invoiceId?: string;
  wsSubscriptions: Array<(msg: IWebSocketMessage) => void>;
  attachments: IAttachment[];
  loading: boolean;

  selectedFiles: UploadableFile[];
}

const wsStore = useSocketStore();

export const useAttachmentsStore = defineStore({
  id: 'attachments',
  state: (): AttachmentsStore => {
    return {
      attachments: [],
      wsSubscriptions: [],
      loading: false,

      selectedFiles: [],
    };
  },
  getters: {},
  actions: {
    async fetchAttachments(invoiceId: string) {
      this.clearStore();
      this.invoiceId = invoiceId;
      this.attachments = [];
      this.loading = true;
      try {
        const response = await attachmentService.attachmentsList(invoiceId);
        if (this.invoiceId === invoiceId && response.data) {
          this.attachments = response.data;
        }
      } catch (ex) {
        console.error('Failed to fetch attachments', ex);
      }
      const addSubscription = (msg: IWebSocketMessage) => {
        console.log('Attachments store got AttachmentAdded msg', msg);
        this.addAttachmentFromEvent(msg.data as IAttachment);
      };
      const removeSubscription = (msg: IWebSocketMessage) => {
        console.log('Attachments store got AttachmentsDeleted msg', msg);
        this.removeAttachmentFromEvent(msg.data as IAttachment);
      };
      wsStore.subscribeToAction('AttachmentAdded', addSubscription);
      wsStore.subscribeToAction('AttachmentDeleted', removeSubscription);
      this.wsSubscriptions.push(addSubscription, removeSubscription);
      this.loading = false;
    },
    addAttachmentFromEvent(item: IAttachment) {
      if (item.id === this.invoiceId) {
        if (
          !this.attachments.some(
            (cmt) => cmt.id === item.id && cmt.rk === item.rk
          )
        ) {
          this.attachments.push(item);
        }
      }
    },
    removeAttachmentFromEvent(item: IAttachment) {
      if (item.id === this.invoiceId) {
        this.attachments = this.attachments.filter(
          (cmt) => !(cmt.id === item.id && cmt.rk === item.rk)
        );
      }
    },
    async addAttachment(item: IAttachment) {
      if (item.id === this.invoiceId) {
        this.addAttachmentFromEvent(item);
        return item;
      }
      return null;
    },
    async deleteAttachment(item: IAttachment) {
      if (item.id === this.invoiceId) {
        const response = await attachmentService.deleteAttachment(
          item.id,
          item.rk
        );
        if (response.status) {
          this.removeAttachmentFromEvent(item);
        }
      }
    },
    async getS3ocrUrl(item: IAttachment) {
      if (item.id === this.invoiceId) {
        const response = await attachmentService.s3DownloadUrl(
          item.id,
          item.rk
        );
        return response.data?.url;
      }
    },
    clearStore() {
      this.invoiceId = undefined;
      this.wsSubscriptions.forEach((sub) => {
        wsStore.unsubscribeFromAction('AttachmentAdded', sub);
        wsStore.unsubscribeFromAction('AttachmentDeleted', sub);
      });
      this.wsSubscriptions = [];
      this.attachments = [];
    },

    /**
     * Upload
     */

    fileExists(otherId: string) {
      return this.selectedFiles.some(({id}) => id === otherId);
    },
    removeFile(file: UploadableFile) {
      const index = this.selectedFiles.indexOf(file);
      if (index !== -1) this.selectedFiles.splice(index, 1);
    },
    clearFiles() {
      this.selectedFiles = [];
    },
  },
});
if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useAttachmentsStore, import.meta.hot))
}
