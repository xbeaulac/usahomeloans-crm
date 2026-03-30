import { useAuthStore } from '@/stores/auth';
import { type IWebSocketMessage, useSocketStore } from '@/stores/websocket';
import { watch } from 'vue';
import { acceptHMRUpdate, defineStore, storeToRefs } from 'pinia';
import { useToast } from 'vue-toastification';

const authStore = useAuthStore();
const wsStore = useSocketStore();
const toast = useToast();

export interface ISubChannelMsg {
  channel: string;
}

export interface IChatMsg {
  id?: string;
  rk?: string;
  ts: number;
  to: string;
  from: string;
  message: string;
  expires?: number;
}

export type ChatMessages = IChatMsg[];

export interface IChatLogMsg {
  channel: string;
  messages: ChatMessages;
}

export interface IChatChannel {
  id: string;
  messages: ChatMessages;
  subscribed: boolean;
}

export type ChatChannels = IChatChannel[];

export interface IChatStore {
  channels: ChatChannels;
}

export const useChatStore = defineStore({
  id: 'chat',
  state: (): IChatStore => {
    return {
      channels: []
    };
  },
  getters: {},
  actions: {
    watchAuth() {
      const {isAuthenticated} = storeToRefs(authStore);
      watch(
        isAuthenticated,
        (authenticated: boolean) => {
          if (authenticated) {
            return;
          }
        },
        {immediate: true}
      );
    },
    subChannel(id: string, sendSub: boolean = true): IChatChannel {
      if (!id) throw new Error('blank id given to subChannel');
      let channel: IChatChannel | undefined = this.getChannel(id);
      if (channel) {
        return channel;
      }
      channel = {
        id,
        messages: [],
        subscribed: false
      };
      this.channels.push(channel);
      if (sendSub) {
        wsStore.sendMessage({
          action: 'subChannel',
          status: true,
          data: {channel: id}
        });
      }
      return <IChatChannel>this.getChannel(id);
    },
    unsubChannel(id: string): void {
      const i = this.channels.findIndex((c) => c.id === id);
      if (i > -1) {
        this.channels.splice(i, 1);
        wsStore.sendMessage({
          action: 'unsubChannel',
          status: true,
          data: {channel: id}
        });
      }
    },
    getChannel(id: string): IChatChannel | undefined {
      return this.channels.find((c) => c.id === id);
    },
    sendMsg(id: string, message: string) {
      try {
        const channel = this.getChannel(id);
        if (!channel) {
          console.warn('sendMsg no channel found');
          return;
        }
        if (!message) {
          console.warn('sendMsg no userInput found');
          return;
        }

        wsStore.sendMessage({
          action: 'chatMessage',
          status: true,
          data: {
            to: id,
            from: authStore.user?.nickname || authStore.user?.name,
            message
          } as IChatMsg
        });
      } catch (ex: any) {
        console.log('API ERROR ----- ', ex);
        toast.error(`API Call failed with error ${ex.message}`);
      }
    },
    onChatMessage(msg: IChatMsg) {
      const channel = this.getChannel(msg.to);
      if (!channel) {
        console.warn('onChatMessage got message with unknown channel', msg.to);
        return;
      }
      channel.messages.push(msg);
    },
    onSubChannelMessage(msg: ISubChannelMsg) {
      const chanel: IChatChannel = this.subChannel(msg.channel, false);
      chanel.subscribed = true;
    },
    onChatLogMessage(msg: IChatLogMsg) {
      const chanel: IChatChannel = this.subChannel(msg.channel, false);
      chanel.messages = msg.messages;
    }
  }
});

if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useChatStore, import.meta.hot))
}
const store = useChatStore();

const onChatMessage = (msg: IWebSocketMessage) => {
  console.log('chat store got chatMessage msg', msg);
  store.onChatMessage(msg.data as IChatMsg);
};
wsStore.subscribeToAction('chatMessage', onChatMessage);

const onSubChannelMessage = (msg: IWebSocketMessage) => {
  console.log('chat store got subChannel msg', msg);
  store.onSubChannelMessage(msg.data as ISubChannelMsg);
};
wsStore.subscribeToAction('subChannel', onSubChannelMessage);

const onChatLogMessage = (msg: IWebSocketMessage) => {
  console.log('chat store got onChatLogMessage msg', msg);
  store.onChatLogMessage(msg.data as IChatLogMsg);
};
wsStore.subscribeToAction('chatLog', onChatLogMessage);
