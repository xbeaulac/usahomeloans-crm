<template>
  <div class="dialog" v-if="show" @click.stop="onHideDialog">
    <div @click.stop class="dialog-content">
      <slot></slot>
    </div>
  </div>
</template>

<script>
export default {
  name: "DialogComponent",
  props: {
    show: {
      type: Boolean,
      default: false,
    },
    closeClickDimmed: {
      type: Boolean,
      default: true,
    },
  },
  methods: {
    onHideDialog() {
      if (this.closeClickDimmed) {
        this.$emit("update:show", false);
      }
    },
  },
};
</script>

<style scoped>
.dialog {
  top: 0;
  bottom: 0;
  right: 0;
  left: 0;
  background: rgba(0, 0, 0, 0.5);
  position: fixed;
  display: flex;
  z-index: 100;
}

.dialog-content {
  min-width: 300px;
  min-height: 100px;

  padding: 20px;

  margin: 100px auto auto;
  background: white;
  border-radius: 6px;
}
</style>
