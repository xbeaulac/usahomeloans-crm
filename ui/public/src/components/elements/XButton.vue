<template>
  <button
    class="button-text"
    :class="[mode, icon ? 'icon' : '', icon ? `icon-${icon}` : '']"
  >
    <span
      class="material-symbols-outlined"
    >{{ icon }}</span>
    {{ text }}
  </button>
</template>

<script lang="ts" setup>
import {ref} from 'vue';

interface Props {
  /* eslint-disable vue/require-default-prop */
  text?: string,
  formatText?: boolean,
  icon?: string,
  iconSize?: string,
  iconColor?: string,
  iconAnimate?: boolean,
  fillOnHover?: boolean,
  mode?: 'primary' | 'secondary' | 'tertiary'
}

const props = withDefaults(defineProps<Props>(), {
  formatText: true,
  iconSize: '2.4rem',
  iconAnimate: true,
  fillOnHover: false,
  mode: 'tertiary',
});

const iconSize = ref(props.iconSize ? props.iconSize : '3.2rem');

const buttonGap = ref('0');
if (props.text && props.icon) {
  buttonGap.value = '0.4rem';
}

const buttonHeight = ref('auto');
if (props.text) {
  buttonHeight.value = '4rem';
}

const buttonPadding = ref('1.2rem 1.6rem');
if (props.icon && !props.text) {
  const iconSizeNum = Number(props.iconSize.split(' ')[0].slice(0, 3));
  const buttonPaddingNum = (4.8 - iconSizeNum) / 2;
  buttonPadding.value = `${buttonPaddingNum}rem ${buttonPaddingNum}rem`;
}

const iconCircle = ref(props.icon && props.iconAnimate && !props.text ? '100%' : '0');

const fillOnHover = ref(props.fillOnHover && props.mode === 'tertiary' ? 'hsla(155, 10%, 96%, 1)' : 'transparent');
</script>

<style lang="scss" scoped>
// BUTTONS
button {
  width: fit-content;
  height: v-bind(buttonHeight);
  font-family: var(--sans-serif);
  border-radius: var(--radius);
  display: flex;
  justify-content: center;
  align-items: center;
  gap: v-bind(buttonGap);
  padding: v-bind(buttonPadding);
  border: none;
  transition: all 0.18s;
}

button:hover {
  cursor: pointer;
}

//.button-text {
//  text-transform: capitalize;
//  font-size: g.$t4;
//  font-weight: 500;
//}

.material-symbols-outlined {
  font-size: v-bind(iconSize);
}
</style>
