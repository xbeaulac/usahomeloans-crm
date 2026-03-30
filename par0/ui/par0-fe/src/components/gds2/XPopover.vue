<template>
  <Popover v-slot="{ open }" class="relative w-full">
    <slot :open="open" />
    <transition
      enter-active-class="transition duration-200 ease-out"
      enter-from-class="translate-y-1 opacity-0"
      enter-to-class="translate-y-0 opacity-100"
      leave-active-class="transition duration-150 ease-in"
      leave-from-class="translate-y-0 opacity-100"
      leave-to-class="translate-y-1 opacity-0"
    >
      <PopoverPanel
        :class="position"
        class="popover-panel absolute z-10 bg-ui-100 shadow-xl rounded-lg p-2"
        v-bind="$attrs"
      >
        <slot name="content" />
      </PopoverPanel>
    </transition>
  </Popover>
</template>

<script lang="ts">
export default {
  inheritAttrs: false
};
</script>

<script lang="ts" setup>
import {Popover, PopoverPanel} from '@headlessui/vue';
import {computed} from 'vue';

interface Props {
  position?: 'top' | 'top-left' | 'top-right' | 'bottom' | 'bottom-left' | 'bottom-right' | 'left' | 'lower-left' | 'upper-left' | 'right' | 'lower-right' | 'upper-right';
  offset?: number | string;
}

const props = withDefaults(defineProps<Props>(), {
  position: 'bottom',
  offset: 3
});

const position = computed(() => {
  if (props.position === 'bottom-right') return '';
  if (props.position === 'bottom') return 'left-1/2 -translate-x-1/2';
  if (props.position === 'bottom-left') return 'right-0';
  if (props.position === 'lower-left') return 'top-0 right-full';
  if (props.position === 'left') return 'bottom-1/2 right-full translate-y-1/2';
  if (props.position === 'upper-left') return 'bottom-0 right-full';
  if (props.position === 'top-left') return 'bottom-full right-0';
  if (props.position === 'top') return 'bottom-full left-1/2 -translate-x-1/2';
  if (props.position === 'top-right') return 'bottom-full';
  if (props.position === 'upper-right') return 'bottom-0 left-full';
  if (props.position === 'right') return 'bottom-1/2 left-full translate-y-1/2';
  if (props.position === 'lower-right') return 'top-0 left-full';
  return '';
});

const margin = computed(() => {
  const offsetRem = Number(props.offset) / 4;
  if (props.position === 'bottom' || props.position === 'bottom-left' || props.position === 'bottom-right') return `${offsetRem}rem 0 0 0`;
  if (props.position === 'left' || props.position === 'upper-left' || props.position === 'lower-left') return `0 ${offsetRem}rem 0 0`;
  if (props.position === 'top' || props.position === 'top-left' || props.position === 'top-right') return `0 0 ${offsetRem}rem 0`;
  if (props.position === 'right' || props.position === 'upper-right' || props.position === 'lower-right') return `0 0 0 ${offsetRem}rem`;
  return `0 0 ${offsetRem}rem 0`;
});
</script>

<style lang="scss" scoped>
.popover-panel {
  margin: v-bind(margin);
}
</style>

