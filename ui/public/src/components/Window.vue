<template>
  <div
    v-if="win"
    :id="id"
    ref="the_window"
    class="window"
  >
    <div
      class="title-bar draggable"
      @mousedown.prevent="mouseDown"
      @mouseup.prevent="mouseUp"
    >
      <span class="title">{{ title }}</span>
      <div>
        <span
          v-if="win.windowButtons.includes('minimize') && !win.minimized"
          class="material-icons window-btn"
          title="minimize"
          @click.prevent="winStore.minimizeWindow(id)"
        >
          remove
        </span>
        <span
          v-if="win.windowButtons.includes('minimize') && win.minimized"
          class="material-icons window-btn"
          title="restore"
          @click.prevent="winStore.restoreWindow(id)"
        >
          web_asset
        </span>
        <span
          v-if="win.windowButtons.includes('close')"
          class="material-icons window-btn"
          title="close"
          @click="winStore.closeWindow(id)"
        >
          close
        </span>
      </div>
    </div>
    <div
      :id="id + '_content'"
      class="content"
    >
      <component
        :is="content"
        :args="args"
        :win-id="id"
      />
    </div>
  </div>
</template>

<script lang="ts" setup>
import {
  type IWindow,
  type Pos2d,
  useWindowStore,
} from '@/stores/windowManager';
import type {Component, PropType} from 'vue';
import {onMounted, ref, watch} from 'vue';

const winStore = useWindowStore();
const the_window = ref<HTMLElement | null>(null);
const props = defineProps({
  id: {type: String, required: true},
  title: {type: String, default: ''},
  content: {type: Object as PropType<Component>, required: true},
  args: {type: Object, required: true},
});
const win: IWindow | undefined = winStore.getWindow(props.id);
onMounted(() => {
  if (!win) {
    console.warn('win not found for id ', props.id);
    return;
  }
  win.el = the_window.value;
  if (!win?.el) {
    console.warn('win dom element not found for id ', props.id);
    return;
  }
  win.el.style.left = `${win.position.x}px`;
  win.el.style.top = `${win.position.y}px`;
  watch(winStore.mousePos, (pos) => {
    mouseMove(pos);
  });
});

const dragData = {
  x: 0,
  y: 0,
  ox: 0,
  oy: 0,
  dragging: false,
};
// const click = () => {
// console.log('click');
// dragData.dragging = false;
// winStore.focusWindow(props.args.id);
// };
const mouseDown = (evt: MouseEvent) => {
  // console.log({mouseDown: evt});
  dragData.x = evt.x;
  dragData.y = evt.y;
  if (!win?.el) {
    console.warn('no window el in window_mousedown');
    return;
  }
  dragData.ox = evt.x - win.position.x;
  dragData.oy = evt.y - win.position.y;
  dragData.dragging = true;
  winStore.focusWindow(props.id);
};
const mouseMove = (evt: Pos2d) => {
  if (!dragData.dragging) return;
  // console.log({mouseMove: evt});
  dragData.x = evt.x;
  dragData.y = evt.y;

  if (!win?.el) {
    console.warn('no window el in window_mousemove');
    return;
  }
  if (!evt.x || !evt.y) {
    console.warn('coords in window_mousemove');
    return;
  }
  win.position.x = evt.x - dragData.ox;
  win.position.y = evt.y - dragData.oy;
  win.el.style.left = `${win.position.x}px`;
  win.el.style.top = `${win.position.y}px`;
};

const mouseUp = (evt: MouseEvent) => {
  // console.log({MouseUp: evt});
  dragData.x = evt.x;
  dragData.y = evt.y;
  dragData.dragging = false;
};
</script>
<style lang="scss" scoped>
$header_height: 25px;
.window {
  position: absolute;
  left: 5px;
  top: 100px;
  display: block;
  width: 500px;
  //max-height: 500px;
  box-shadow: 0 0 20px rgba(0, 0, 0, 0.25);
  background-color: white;
  text-align: left;
  z-index: 1000;
  border-radius: 1.2rem 1.2rem 1.2rem 0;
  transition: height 0.25s;

  .title-bar {
    top: 0;
    left: 0;
    right: 0;
    margin: 0;
    padding: 1.2rem;
    font-weight: bold;
    font-size: 1.5rem;
    cursor: move;
    user-select: none;
    display: flex;
    align-items: center;
    justify-content: space-between;

    .title {
      margin-left: 5px;
    }

    .window-btn {
      transition-duration: 0.25s;
      cursor: pointer;
      border-radius: 50%;
      font-size: 2.4rem;
      font-weight: 600;
      padding: 0 0.2rem;
    }
  }

  .content {
    width: 100%;
    padding: 0;
    font-size: 1.25rem;
    font-weight: normal;

    transition: display 5s;
    transition-delay: 5s;
  }
}

.window.focused {
  z-index: 2000;
}

.window.minimized {
  height: fit-content;
  overflow: hidden;
  transition: height 0.25s;

  .content {
    display: none;
    transition: display 5s;
  }
}
</style>
