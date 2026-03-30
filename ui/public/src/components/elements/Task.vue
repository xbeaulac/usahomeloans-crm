<template>
  <XGrid class="card" columns="1fr auto" p-h="s3" p-v="s2" rows="2.8rem auto">
    <XFlex align-cross="center" gap="0.8rem" @click="showModal('taskDetail'+taskNum)">
      <X class="task-num" color="tertiary" type="h5">{{ taskNum }}</X>
      <X bold type="h5">Lorem Ipsum</X>
    </XFlex>
    <Transition>
      <Popper
        :hover="false"
        arrow
        class="light popper-container"
        offset-distance="-15"
        placement="left-start"
        style="cursor: default"
        @click.stop
      >
        <XButton icon="more_vert" size="small" type="borderless" />
        <template #content>
          <XFlex direction="column" gap="0.8rem">
            <XButton icon-left="check" type="primary">Complete</XButton>
            <XButton
              icon-left="edit" type="borderless"
              @click="showModal('taskEdit'+taskNum)"
            >
              Edit Task
            </XButton>
            <XButton icon-left="delete" type="borderless">Remove</XButton>
          </XFlex>
        </template>
      </Popper>
    </Transition>
    <p class="task-desc text" @click="showModal('taskDetail'+taskNum)">
      Laoreet suspendisse interdum libero id faucibus nisl tincidunt.
    </p>

    <vue-final-modal
      v-if="taskDetailModal"
      v-model="taskDetailModal.show"
      :click-to-close="false"
      classes="modal-container task-detail"
      content-class="modal-content"
    >
      <TaskDetail :task-num="taskNum" />
    </vue-final-modal>

    <vue-final-modal
      v-if="taskEditModal"
      v-model="taskEditModal.show"
      :click-to-close="false"
      classes="modal-container task-edit"
      content-class="modal-content"
    >
      <TaskEdit :task-num="taskNum" />
    </vue-final-modal>
  </XGrid>
</template>

<script lang="ts" setup>
import XFlex from '@/components/gds/elements/XFlex.vue';
import XGrid from '@/components/gds/elements/XGrid.vue';
import X from '@/components/gds/elements/X.vue';
import {IModal, useModalStore} from '@/stores/modal';
import TaskDetail from '@/views/TaskDetail.vue';
import TaskEdit from '@/views/TaskEdit.vue';
import XButton from '@/components/gds/elements/XButton.vue';
import Popper from 'vue3-popper';

const modalStore = useModalStore();
const {showModal, addModal} = modalStore;


const props = defineProps({
  taskNum: {type: Number, required: true}
});
const taskDetailModal: IModal = addModal('taskDetail'+props.taskNum);
const taskEditModal: IModal = addModal('taskEdit'+props.taskNum);

</script>

<style lang="scss" scoped>
.popper-container {
  justify-self: end;
  align-self: start;
  position: relative;
  --c81fc0a4: 100 !important;
}

.card {
  background-color: var(--ui-bg-primary);
  border-radius: var(--radius);
  box-shadow: var(--shadow2);
}

.task-num {
  font-weight: 600;
}

.more-button {
  height: fit-content;
}
</style>
