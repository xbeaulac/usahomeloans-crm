<template>
  <router-link
    v-if="to"
    ref="XButton"
    class="x-button"
    :to="to"
    :class="[
      type,
      size,
      textColor,
      { disabled, icon, rounded, bold, italic, underline },
    ]"
  >
    <span v-if="iconLeft && !icon" class="icon x-button-icon-left material-icons">{{ iconLeft }}</span>
    <span v-if="!icon" :class="['x-button-text', textClass]"><slot /></span>
    <span v-else-if="icon" class="icon x-button-icon material-icons">{{ icon }}</span>
    <span v-if="iconRight && !icon" class="icon x-button-icon-right material-icons">{{
      iconRight
    }}</span>
  </router-link>
  <component
    :is="tag"
    v-else
    ref="XButton"
    class="x-button"
    :href="href"
    :target="href ? target : undefined"
    :disabled="disabled ? disabled : undefined"
    :class="[
      type,
      size,
      textColor,
      { disabled, icon, rounded, bold, italic, underline },
    ]"
  >
    <span v-if="iconLeft && !icon" class="icon x-button-icon-left material-icons">{{ iconLeft }}</span>
    <span v-if="!icon" :class="['x-button-text', textClass]"><slot /></span>
    <span v-else-if="icon" class="icon x-button-icon material-icons">{{ icon }}</span>
    <span v-if="iconRight && !icon" class="icon x-button-icon-right material-icons">{{
      iconRight
    }}</span>
  </component>
</template>

<script setup lang="ts">
import {computed, onMounted, ref, toRef} from 'vue';
import {
  colorType,
  spacingType,
  textType,
  useUIStore
} from '@/stores/gds/uiStore';
const store = useUIStore();
const { reactiveStyles, getColor, getMargin } = store;

/* eslint-disable vue/require-default-prop */
interface Props {
  size?: 'large' | 'medium' | 'small';
  type?: 'primary' | 'secondary' | 'borderless' | 'text';
  textType?: textType;
  textColor?: colorType;
  align?:
    | 'flex-start'
    | 'flex-end'
    | 'center'
    | 'space-between'
    | 'space-around'
    | 'space-evenly';
  bold?: boolean;
  italic?: boolean;
  underline?: boolean;
  width?: string;
  icon?: string;
  iconColor?: colorType;
  iconRight?: string;
  iconLeft?: string;
  rounded?: boolean;
  to?: string | object;
  href?: string;
  target?: '_self' | '_blank' | '_parent' | '_top';
  disabled?: boolean;
  m?: spacingType;
  mT?: spacingType;
  mR?: spacingType;
  mB?: spacingType;
  mL?: spacingType;
  mV?: spacingType;
  mH?: spacingType;
}

// eslint-disable-next-line no-undef
const props = withDefaults(defineProps<Props>(), {
  size: 'medium',
  type: 'secondary',
  width: 'fit-content',
  align: 'center',
  textColor: 'content1',
  rounded: false,
  target: '_blank',
  disabled: false,
  underline: false,
  textType: 'p2',
});

/* eslint-disable vue/return-in-computed-property */
const buttonHeight = computed(() => {
  if (props.size === 'large') return '5.2rem';
  if (props.size === 'medium') return '4rem';
  if (props.size === 'small') return '2.8rem';
});
const buttonWidth = computed(() => {
  if (props.icon) return buttonHeight.value;
  return props.width;
});

const textClass = computed(() => {
  if (props.type === 'text') {
    return props.textType;
  } else {
    if (props.size === 'large') return 'h4';
    if (props.size === 'medium') return 'h5';
    if (props.size === 'small') return 'h6';
  }
});

const color = computed(() => {
  if (props.textColor) {
    if (props.textColor === 'primary') return 'var(--primary-base)';
    else return `var(--ui-${props.textColor})`;
  } else {
    return undefined;
  }
});

const boxShadow = computed(() => {
  if (props.underline && props.type === 'text')
    return `0 0.1rem 0 ${color.value}`;
  return undefined;
});

const to = computed(() => {
  if (props.disabled) return '';
  return props.to;
});
const href = computed(() => {
  if (props.disabled) return '';
  return props.href;
});

const tag = computed(() => {
  if (props.href) return 'a';
  return 'button';
});

const XButton = ref();
onMounted(() => {
  reactiveStyles(props.to ? XButton.value.$el : XButton.value, {
    width: buttonWidth,
    margin: getMargin(props),
    color: getColor(props.textColor),
    boxShadow,
    'justify-content': toRef(props, 'align'),
  });
});
</script>

<style scoped lang="scss">
a,
a:link,
a:visited,
button {
  border: var(--border) transparent;
  border-radius: var(--radius);

  font-family: var(--sans-serif);
  text-decoration: none;
  cursor: pointer;
  user-select: none;

  display: flex;
  flex-direction: row;
  align-items: center;

  transition: all 0.18s;
}

.icon.rounded {
  border-radius: 9999rem;
}

a:focus-visible,
button:focus-visible:enabled {
  outline: var(--border) var(--primary-base);
  outline-offset: 0.2rem;
  transition: 0s;
}

a:disabled,
button:disabled {
  cursor: default;
}

//BUTTON SIZES
.large {
  height: 5.2rem;
  padding: var(--s3) var(--s4);
  gap: var(--s2);

  .icon {
    font-size: 2.4rem;
  }
}

.medium {
  height: 4rem;
  padding: var(--s2) var(--s3);
  gap: var(--s2);

  .icon {
    font-size: 2rem;
  }
}

.small {
  height: 2.8rem;
  padding: var(--s) var(--s2);
  gap: var(--s);

  .icon {
    font-size: 1.6rem;
  }
}

// BUTTON TYPES - Primary
.primary {
  background: var(--primary-base);
  box-shadow: var(--shadow2);
  color: var(--white);

  span {
    color: var(--white);
  }
}

a.borderless:hover,
a.borderless:focus-visible,
.primary:hover:enabled {
  background-color: var(--primary-hover);
}

a.primary:active,
.primary:active:enabled {
  background-color: var(--primary-pressed);
}

a.primary.disabled,
.primary:disabled {
  background-color: var(--primary-disabled);
  color: var(--white-disabled);

  span {
    color: var(--white-disabled);
  }
}

// BUTTON TYPES - Secondary
a:link.secondary,
a:visited.secondary,
.secondary {
  background: var(--ui-bg-primary);
  //color: var(--ui-content1);
  border: var(--border) var(--ui-border);
  box-shadow: var(--shadow1);

  span {
    //color: var(--ui-content1);
  }
}

a:hover.secondary:enabled,
a.secondary:focus-visible,
.secondary:hover:enabled,
.secondary:focus-visible:enabled {
  background: var(--ui-bg-secondary);
}

a.secondary:active,
.secondary:active:enabled {
  background: var(--ui-bg-primary);
}

a:link.secondary:disabled,
.secondary:disabled {
  color: var(--ui-content1-disabled);
  background: var(--ui-bg-primary-disabled);
  border: var(--border) var(--ui-border-disabled);

  span {
    color: var(--ui-content1-disabled);
  }
}

// BUTTON TYPES - Borderless
.borderless {
  background: none;
  color: var(--primary-base);

  span {
    color: var(--primary-base);
  }
}

a.borderless:hover,
a.borderless:focus-visible,
.borderless:hover:enabled,
.borderless:focus-visible:enabled {
  background: var(--primary-bg);
}

a.borderless:active,
.borderless:active:enabled {
  color: var(--primary-pressed);
  background: none;
}

a.borderless.disabled,
.borderless:disabled {
  color: var(--primary-disabled);

  span {
    color: var(--primary-disabled);
  }
}

.text.underline:hover {
  box-shadow: 0 0.1rem 0 transparent;
}

.text {
  background: none;
  //height: fit-content;
  &.primary span,
  &.primary {
    color: var(--primary-base);
  }
  &.primary:hover {
    color: var(--primary-hover);
  }
  &.primary:active {
    color: var(--primary-pressed);
  }
  &.content1 span,
  &.content1 {
    color: var(--ui-content1);
  }
  &.content1:hover {
    color: var(--ui-content2);
  }
  &.content2 span,
  &.content2 {
    color: var(--ui-content2);
  }
  &.content2:hover {
    color: var(--ui-content1);
  }
  &.content3 span,
  &.content3 {
    color: var(--ui-content3);
  }
  &.content3:hover {
    color: var(--ui-content2);
  }
}
</style>
