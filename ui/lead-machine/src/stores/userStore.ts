import type { IAjaxResponse } from "@/common/httpService";

import router from "@/router";
import { acceptHMRUpdate, defineStore, storeToRefs } from "pinia";
import type {
  IUser,
  IUserMsg
} from "@/types/lead-types";
import { blankLead } from "@/types/lead-types";
import userService from "@/integration/userService";
import { titleCase } from "@/common/utils";
import { useAuthStore } from "@/stores/auth";
import type { ComputedRef } from "vue";
import { computed, type Ref, ref, watch } from "vue";
import { type IWebSocketMessage, useSocketStore } from "@/stores/websocket";

const wsStore = useSocketStore();


export interface IUserStore {
  useMockData: Ref<boolean>;
  userList: Ref<IUser[]>;
  numUsers: ComputedRef<number>;
  userListLoad: () => void,
  updateUser: (user: IUserMsg) => void,
}


export const useUserStore = defineStore("user", (): IUserStore => {
  const useMockData = ref(false);
  const userList = ref([] as IUser[]);
  const numUsers = computed(() => userList.value.length);

  function userListLoad() {

    // TODO get list of leads
    userService.getUsers().then((data: IAjaxResponse<IUser[]>) => {
      if (!data.data) {
        console.error(
          "Cannot get Lead data",
          data.message || "Error",
          data
        );
        return;
      }
      userList.value = data.data;
      console.log("user_list ", userList.value);
    });
  }


  // Future function for handling WS updates
  function updateUser(user: IUserMsg) {
    // const idx = userList.value.findIndex((item) => item.id === user.id);
    // if (idx !== -1) {
    //   console.log("replace");
    //   userList.value[idx] = user;
    // } else {
    //   console.log("append");
    //   userList.value.push(user);
    // }
  }


  return {
    numUsers,
    useMockData,
    userList,
    userListLoad,
    updateUser
  };
});

if (import.meta.hot) {
  import.meta.hot.accept(acceptHMRUpdate(useUserStore, import.meta.hot));
}

const userStateChange = (msg: IWebSocketMessage) => {
  console.log("lead store got insertLead msg", msg);
  const store = useUserStore();
  store.updateUser(msg.data as IUserMsg);
};

// Subscribe to WS message userStateChange
wsStore.subscribeToAction("userStateChange", userStateChange);

