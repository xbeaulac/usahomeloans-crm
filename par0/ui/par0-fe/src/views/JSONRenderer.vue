<template>
  <div class="container">
    <h1>JSON</h1>
    <div>
      <pre class="json_data">{{ jsonData }}</pre>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRoute } from "vue-router";
import axios from "axios";
import { ref } from "vue";

const route = useRoute();
let jsonData = ref(null);
const signedUrl = route.query.signedUrl as string;
axios.get(signedUrl).then(
  (resp) => {
    jsonData.value = resp?.data;
  },
  (err) => {
    console.log("!!", err);
  }
);
</script>

<style>
.json_data {
  font-size: 1.4rem;
}
</style>
