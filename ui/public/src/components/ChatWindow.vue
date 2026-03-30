<template>
  <div
    ref="chatContainer"
    class="chat"
  >
    <div
      ref="chatLog"
      class="chat-log"
    >
      <div
        v-for="msg in channel.messages"
        :key="msg.rk"
        class="chat-message"
      >
        <UserPopper />
        <div>
          <div class="msg-from-ts">
            <span class="msg-from">{{ msg.from }}</span>
            <span class="msg-ts">{{ formatTs(msg.ts) }}</span>
          </div>
          <p class="msg-message">
            {{ msg.message }}
          </p>
        </div>
      </div>
    </div>
  </div>
  <div class="footer">
    <input
      v-model="userInput"
      :disabled="!channel.subscribed"
      :placeholder="
        channel.subscribed && wsStore.isConnected
          ? 'Type message here. Press Enter to send.'
          : 'Connecting to channel.'
      "
      autocomplete="off"
      maxlength="3000"
      name="chat_input"
      type="text"
      @keyup.enter="sendMsg"
    >
  </div>
</template>

<script lang="ts" setup>
import {type IChatChannel, useChatStore} from '@/stores/chat';
import {useSocketStore} from '@/stores/websocket';
import type {PropType, Ref, WatchStopHandle} from 'vue';
import {onMounted, onUnmounted, ref, watch} from 'vue';
import dayjs from 'dayjs';
import UserPopper from '@/components/buttons/UserPopper.vue';

const chatLog: Ref<HTMLElement | null> = ref(null);
const chatContainer: Ref<HTMLElement | null> = ref(null);
const chatStore = useChatStore();

const wsStore = useSocketStore();

interface IChatArgs {
  channelId: string;
}

const props = defineProps({
  winId: {type: String, required: true},
  args: {type: Object as PropType<IChatArgs>, required: true},
});
const channel: IChatChannel = chatStore.subChannel(props.args.channelId);
const userInput: Ref<string> = ref<string>('');
let stopLogWatch: WatchStopHandle | undefined;
onMounted(() => {
  // console.log('chat win args', props.args);
  stopLogWatch = watch(channel, () => {
    setTimeout(
      () =>
        chatContainer.value?.scrollTo({
          top: chatLog.value?.scrollHeight,
          behavior: 'smooth',
        }),
      100
    );
  });
});
onUnmounted(() => {
  // console.log('chat win closed', props.args.channelId);
  if (stopLogWatch) {
    stopLogWatch();
    stopLogWatch = undefined;
    chatStore.unsubChannel(props.args.channelId);
  }
});
const sendMsg = () => {
  chatStore.sendMsg(props.args.channelId, userInput.value);
  userInput.value = '';
};
const formatTs = (ts: number): string => {
  const d = dayjs(ts);
  return d.format('hh:mm A');
};
</script>
<style lang="scss" scoped>
.chat {
  height: 100%;
  font-family: "Noto Sans", sans-serif;
  font-weight: normal;
  min-height: 150px;
  max-height: 350px;
  overflow-y: auto;

  .chat-log {
    padding: 0 1.2rem;
    width: 100%;
    //overflow-y: auto;

    .chat-message {
      display: flex;
      gap: 0.8rem;
      margin-bottom: 0.8rem;

      .msg-from-ts {
        display: flex;
        gap: 0.8rem;
        align-items: center;
        margin-bottom: 0.8rem;
      }

      .msg-from {
        font-weight: 700;
        font-size: 1.3rem;
      }

      .msg-ts {
        font-weight: normal;
        font-size: 1.1rem;
        color: #787878;
      }

      .msg-message {
        width: 100%;
      }
    }
  }
}

.footer {
  left: 0;
  right: 0;
  color: black;
  padding: 0;
  user-select: none;

  input {
    width: 100%;
    font-size: 1.6rem;
    text-indent: 1.6rem;
    padding: 1.2rem 0;
    border: none;
    background-color: #efefef;
    border-bottom-right-radius: 1.2rem;
  }
}
</style>
