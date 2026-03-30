import { acceptHMRUpdate, defineStore } from 'pinia';
import type {IInvoiceComment} from '@/types/general';
import invoiceCommentService from '@/integration/InvoiceCommentService';
import type {IWebSocketMessage} from '@/stores/websocket';
import {useSocketStore} from '@/stores/websocket';

interface InvoiceCommentsStore {
  invoiceId?: string;
  wsSubscriptions: Array<(msg: IWebSocketMessage) => void>;
  comments: IInvoiceComment[];
  loading: boolean;
}

const wsStore = useSocketStore();

export const useInvoiceCommentsStore = defineStore({
  id: 'invoiceComments',
  state: (): InvoiceCommentsStore => {
    return {
      comments: [],
      wsSubscriptions: [],
      loading: false,
    };
  },
  getters: {},
  actions: {
    async fetchComments(invoiceId: string) {
      this.clearStore();
      this.invoiceId = invoiceId;
      this.comments = [];
      this.loading = true;
      try {
        const commentsResponse = await invoiceCommentService.readComments(
          invoiceId
        );
        if (this.invoiceId === invoiceId && commentsResponse.data) {
          this.comments = commentsResponse.data;
        }
      } catch (ex) {
        console.error('Failed to fetch comments', ex);
      }
      const addSubscription = (msg: IWebSocketMessage) => {
        console.log('Comment store got InvoiceCommentAdded msg', msg);
        this.addCommentFromEvent(msg.data as IInvoiceComment);
      };
      const removeSubscription = (msg: IWebSocketMessage) => {
        console.log('Comment store got InvoiceCommentDeleted msg', msg);
        this.removeCommentFromEvent(msg.data as IInvoiceComment);
      };
      const updateSubscription = (msg: IWebSocketMessage) => {
        console.log('Comment store got InvoiceCommentUpdated msg', msg);
        this.updateCommentFromEvent(msg.data as IInvoiceComment);
      };
      wsStore.subscribeToAction('InvoiceCommentAdded', addSubscription);
      wsStore.subscribeToAction('InvoiceCommentDeleted', removeSubscription);
      wsStore.subscribeToAction('InvoiceCommentUpdated', updateSubscription);
      this.wsSubscriptions.push(addSubscription, removeSubscription);
      this.loading = false;
    },
    addCommentFromEvent(comment: IInvoiceComment) {
      if (comment.id === this.invoiceId) {
        if (
          !this.comments.some(
            (cmt) => cmt.id === comment.id && cmt.rk === comment.rk
          )
        ) {
          this.comments.push(comment);
        }
      }
    },
    removeCommentFromEvent(comment: IInvoiceComment) {
      if (comment.id === this.invoiceId) {
        this.comments = this.comments.filter(
          (cmt) => !(cmt.id === comment.id && cmt.rk === comment.rk)
        );
      }
    },
    updateCommentFromEvent(comment: IInvoiceComment) {
      if (comment.id === this.invoiceId) {
        this.comments = this.comments.map((cmt) => {
          if (cmt.id === comment.id && cmt.rk === comment.rk) {
            return comment;
          } else {
            return cmt;
          }
        });
      }
    },
    async deleteComment(comment: IInvoiceComment) {
      if (comment.id === this.invoiceId) {
        const response = await invoiceCommentService.deleteComment(
          comment.id,
          comment.rk
        );
        if (response.status) {
          this.removeCommentFromEvent(comment);
        }
      }
    },
    async updateComment(comment: IInvoiceComment) {
      if (comment.id === this.invoiceId) {
        const response = await invoiceCommentService.modifyComment(comment.id, {
          rk: comment.rk,
          author_name: comment.authorName,
          text: comment.text,
        });
        if (response.status) {
          const updatedComment = response.data as IInvoiceComment;
          this.updateCommentFromEvent(updatedComment);
          return updatedComment;
        }
      }
      return null;
    },
    async addComment(invoiceId: string, authorName: string, text: string) {
      if (invoiceId === this.invoiceId) {
        const response = await invoiceCommentService.addComment(invoiceId, {
          author_name: authorName,
          text,
        });
        if (response.status && response.data?.id === this.invoiceId) {
          const newComment = response.data as IInvoiceComment;
          this.addCommentFromEvent(newComment);
          return newComment;
        }
      }
      return null;
    },
    clearStore() {
      this.invoiceId = undefined;
      this.wsSubscriptions.forEach((sub) => {
        wsStore.unsubscribeFromAction('InvoiceCommentAdded', sub);
      });
      this.wsSubscriptions = [];
      this.comments = [];
    },
  },
});
if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useInvoiceCommentsStore, import.meta.hot))
}
