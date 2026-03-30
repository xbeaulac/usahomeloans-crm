<template>
  <XFlex
    direction="column"
    gap="0.8rem"
    :width="width"
    :m="margin"
    :inline="inline"
  >
    <XLabel
      v-if="label || labelIcon || required"
      :id-for="id || label ? label.split(' ').join('-') : undefined"
      :required="required"
      :icon="labelIcon"
      :color="labelColor"
    >
      {{ label }}
    </XLabel>
    <div class="input">
      <slot />
    </div>
    <XMessage
      v-if="hintText || errorMsg || successMsg"
      :hint="hintText"
      :error-msg="errorMsg"
      :success-msg="successMsg"
    />
  </XFlex>
</template>

<script setup lang="ts">
import XLabel from '@/components/gds/elements/XLabel.vue';
import XMessage from '@/components/gds/elements/XMessage.vue';
import XFlex from '@/components/gds/elements/XFlex.vue';
import { withDefaults } from 'vue';

/* eslint-disable vue/require-default-prop */
interface Props {
  margin?: string;
  width?: string;
  id?: string | unknown;
  label?: string;
  labelIcon?: string;
  labelColor?: 'secondary' | 'primary';
  required?: boolean;
  hintText?: string;
  errorMsg?: string;
  successMsg?: string;
  inline?: boolean;
}

// eslint-disable-next-line no-undef
withDefaults(defineProps<Props>(), {
  width: '100%',
  required: false,
});
</script>

<style scoped lang="scss">
.input {
  position: relative;
  width: 100%;
}
</style>
