import {useAuthStore} from '@/stores/auth';
import type {Component} from 'vue';
import {markRaw, watch} from 'vue';
import { acceptHMRUpdate, defineStore, storeToRefs } from 'pinia';

export interface Pos2d {
  x: number;
  y: number;
}

export interface Dim2d {
  width: number;
  height: number;
}

export type WindowButton = 'minimize' | 'close';
export type WindowButtons = WindowButton[];

export interface IWindow {
  id: string;
  el: HTMLElement | null;
  position: Pos2d;
  size: Dim2d;
  focused: boolean;
  minimized: boolean;
  title: string;
  content: Component;
  windowButtons: WindowButtons;
  modal: boolean;
  args: Record<string, any>;
}

export type Windows = IWindow[];

export interface IWindowStore {
  lastId: number;
  windows: Windows;
  activeWindow: IWindow | undefined;
  mousePos: Pos2d;
}

export const useWindowStore = defineStore({
  id: 'window_man',
  state: (): IWindowStore => {
    return {
      lastId: 0,
      windows: [],
      activeWindow: undefined,
      mousePos: {x: 0, y: 0},
    };
  },
  getters: {
    winById(store) {
      return (id: string) => store.windows.find((win) => win.id === id);
    },
  },
  actions: {
    watchAuth() {
      const authStore = useAuthStore();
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
    updateMousePos(x: number, y: number) {
      this.mousePos.x = x;
      this.mousePos.y = y;
    },
    openWindow(
      title: string,
      content: Component,
      windowButtons: WindowButtons = ['minimize', 'close'],
      args: Record<string, any> = {}
    ): IWindow {
      // console.log('open win', title);
      const id = `win_${this.lastId++}`;
      const win: IWindow = {
        id,
        position: {x: 10 + this.lastId * 10, y: 100 + this.lastId * 10},
        size: {width: 300, height: 200},
        focused: false,
        minimized: false,
        el: null,
        title: title || id,
        content: markRaw(content),
        windowButtons,
        modal: false,
        args,
      };
      this.windows.push(win);
      // need time for dom to be ready
      setTimeout(() => this.focusWindow(win.id), 10);

      return <IWindow>this.getWindow(id);
    },
    getWindow(id: string): IWindow | undefined {
      return this.windows.find((win) => win.id === id);
    },
    minimizeWindow(id: string): void {
      // console.log('minimizeWindow', id);
      const win = this.getWindow(id);
      if (!win) return;
      win.minimized = true;
      win.el?.classList.add('minimized');
      // need time for dom to be ready
      setTimeout(() => this.blurWindow(id), 10);
    },
    restoreWindow(id: string): void {
      // console.log('restoreWindow', id);
      const win = this.getWindow(id);
      if (!win) return;
      win.minimized = false;
      win.el?.classList.remove('minimized');
    },
    closeWindow(id: string): void {
      // console.log('closeWindow', id);
      if (this.activeWindow?.id === id) {
        this.activeWindow = undefined;
      }
      this.windows.splice(
        this.windows.findIndex((win) => win.id === id),
        1
      );
    },
    blurAll(): void {
      this.windows.forEach((win) => {
        win.focused = false;
        if (win.el) {
          win.el?.classList.remove('focused');
        }
      });
      this.activeWindow = undefined;
    },
    blurWindow(id: string): void {
      // console.log('blurWindow', id);
      if (this.activeWindow?.id === id) {
        this.activeWindow = undefined;
      }
      const win = this.getWindow(id);
      if (!win) return;
      win.focused = false;
      win.el?.classList.remove('focused');
    },
    focusWindow(id: string): void {
      // console.log('focusWindow', id);
      if (this.activeWindow?.id === id && this.activeWindow?.focused) return;
      this.windows.forEach((win) => {
        if (win.id === id) {
          win.focused = true;
          this.activeWindow = win;
          win.el?.classList.add('focused');
        } else {
          win.focused = false;
          win.el?.classList.remove('focused');
        }
      });
    },
  },
});
if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useWindowStore, import.meta.hot))
}
const store = useWindowStore();
// track mouse pos for better window drag
window.addEventListener('mousemove', (evt: MouseEvent) => {
  store.updateMousePos(evt.x, evt.y);
});
