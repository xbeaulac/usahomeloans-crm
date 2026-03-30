<template>
  <section>
    <div class="header">
      <XButton
        icon="close"
        icon-size="3.2rem"
        @click.stop="modalStore.hideModal('taskEdit'+taskNum)"
      />
      <h3>
        <span class="task-num">{{ taskNum }}</span> Task Edit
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
        mode="primary"
        text="Save Changes"
      />
      <XButton
        class="button-close"
        text="Cancel"
        @click.stop="modalStore.hideModal('taskEdit'+taskNum)"
      />
    </div>
  </section>
</template>

<script lang="ts" setup>
import XInput from '@/components/elements/XInput.vue';
import XButton from '@/components/elements/XButton.vue';
import {useModalStore} from '@/stores/modal';

const modalStore = useModalStore();
const props = defineProps({
  taskNum: {type: Number, required: true}
});
</script>

<style lang="scss" scoped>
.button-container {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: var(--s4);
  margin-top: var(--s16);
}

form {
  //@include g.form()
}

section {
  background-color: var(--ui-bg-primary);
  border-radius: 1rem;
  padding: var(--s4);
}
</style>
