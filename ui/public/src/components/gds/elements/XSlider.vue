<template>
  <InputWrapper
    :id="$attrs.id"
    class="x-slider-container"
    :margin="margin"
    :width="width"
    :label="label"
    :label-icon="labelIcon"
    :label-color="labelColor"
    :required="required"
    :hint-text="hint"
    :error-msg="errorMsg"
    :success-msg="successMsg"
  >
    <input
      class="x-slider"
      :max="max"
      :min="min"
      :placeholder="placeholder"
      :required="required"
      :step="step"
      type="range"
      :value="modelValue"
      @input="$emit('update:modelValue', $event.target.value)"
    >
  </InputWrapper>
</template>

<script setup lang="ts">
import InputWrapper from '@/components/gds/InputWrapper.vue';
import {spacingType, useUIStore} from '@/stores/gds/uiStore';
import {ComputedRef} from 'vue';

const store = useUIStore()
const { getMargin } = store;

/* eslint-disable vue/require-default-prop */
interface Props {
  width?: string;
  label?: string,
  labelIcon?: string;
  labelColor?: 'secondary' | 'primary';
  placeholder?: string,
  required?: boolean,
  min?: number,
  max?: number,
  step?: number,
  modelValue?: unknown,
  hint?: string;
  errorMsg?: string;
  successMsg?: string;
  m?: spacingType;
  mT?: spacingType;
  mR?: spacingType;
  mB?: spacingType;
  mL?: spacingType;
  mV?: spacingType;
  mH?: spacingType;
}

const props = withDefaults(defineProps<Props>(), {
  required: false,
});

defineEmits(['update:modelValue']);

const margin: ComputedRef<string | undefined> = getMargin(props);
</script>

<style scoped lang="scss">

input {
  width: 100%;
  border-radius: var(--radius);
  font-family: var(--sans-serif);
  text-indent: 1.2rem;
  color: var(--ui-content2);
  border: var(--border) var(--ui-border);
  position: relative;
  transition: all 0.18s, background 0s;
}

// RANGE
input[type="range"] {
  -webkit-appearance: none;
  padding: 0;
  height: var(--s3);
  border-radius: var(--radius);
  background: var(--ui-bg-primary);
}

input[type="range"]::-ms-thumb {
  -webkit-appearance: none;
  height: var(--s5);
  width: var(--s5);
  border-radius: 50%;
  background: var(--primary-base);
  cursor: ew-resize;
  box-shadow: var(--shadow3);
}

input[type="range"]::-moz-range-thumb {
  -webkit-appearance: none;
  height: var(--s5);
  width: var(--s5);
  border-radius: 50%;
  background: var(--primary-base);
  cursor: ew-resize;
  box-shadow: var(--shadow3);
}

input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  height: var(--s5);
  width: var(--s5);
  border-radius: 50%;
  background: var(--primary-base);
  cursor: ew-resize;
  box-shadow: var(--shadow3);
}

input[type="range"]::-ms-track {
  padding: 0;
  margin: 0 -0.4rem;
  -webkit-appearance: none;
  box-shadow: none;
  border: none;
  background: transparent;
}

input[type="range"]::-moz-range-track {
  padding: 0;
  margin: 0 -0.4rem;
  -webkit-appearance: none;
  box-shadow: none;
  border: none;
  background: transparent;
}

input[type="range"]::-webkit-slider-runnable-track {
  padding: 0;
  margin: 0 -0.4rem;
  -webkit-appearance: none;
  box-shadow: none;
  border: none;
  background: transparent;
}
</style>
