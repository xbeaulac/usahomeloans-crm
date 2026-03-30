<template>
  <section>
    <div class="header">
      <XButton
        icon="close"
        icon-size="3.2rem"
        @click.stop="modalStore.hideModal('taskAdd')"
      />
      <h3>
        Add a New Task
      </h3>
    </div>
    <form>
      <XInput
        class="span-all"
        label="Title"
      />
      <XInput
        class="span-all"
        label="Description"
        mode="textarea"
      />
    </form>
    <div class="button-container">
      <XButton
        icon="add"
        icon-size="2rem"
        mode="primary"
        text="Add Task"
      />
    </div>
  </section>
</template>

<script lang="ts" setup>
import XInput from '@/components/elements/XInput.vue';
import XButton from '@/components/elements/XButton.vue';
import {useModalStore} from '@/stores/modal';

const modalStore = useModalStore();

</script>

<style lang="scss" scoped>
.button-container {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: var(--s4);
  margin-top: var(--s16);

  .button-close {
    //@include g.button-color("secondary", g.$color-ui-grey01, g.$color-ui-grey01-hover)
  }
}

form {
  //@include g.form()
}
</style>

