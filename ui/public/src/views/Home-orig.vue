<template>
  <section class="hero" :style="backgroundStyle">
    <h1 class="heading-primary">
      USA Home Loans
    </h1>
    <h1 class="heading-primary"><span class="hero-you">Agent Portal</span></h1>

    <CurrentInvoiceChart />
    <br />
    <br />
    <div class="hero-btns">
      <router-link :to="{ name: 'Invoices' }" class="link-primary">
        Invoice Management
      </router-link>
    </div>
  </section>
</template>

<script setup lang="ts">
import { randomRangeInt } from "@/common/utils";
import { onMounted } from "vue";
import CurrentInvoiceChart from "@/components/CurrentInvoiceChart.vue";
import bg1 from "../assets/bg-1.jpeg";
import bg2 from "../assets/bg-2.png";
import bg3 from "../assets/bg-3.png";
import bg4 from "../assets/bg-4.png";

const backgrounds = [bg1, bg2, bg3, bg4];
const background = backgrounds[randomRangeInt(0, backgrounds.length - 1)];

const backgroundStyle = {
  backgroundSize: "cover",
  backgroundImage: `linear-gradient(rgba(248, 250, 249, 0.85),rgba(248, 250, 249, 0.85)), url('${background}')`,
};

onMounted(() => {
  console.log("Home Mounted");
  window.scrollTo(0, 0);
});
</script>

<style scoped>
.home .heading-secondary {
  margin-bottom: 6.4rem;
}

/* -------------------- */
/* HERO SECTION */
/* -------------------- */
.hero {
  display: flex;
  margin: 0 auto;
  max-width: 100vw;
  justify-content: center;
  align-items: center;
  padding: 6.4rem 0;
  background-size: cover;
  flex-direction: column;
  align-items: center;
  justify-content: center;

  /* height: calc(100vh - 72px); */
}

/*
.hero-text-box {
  justify-self: center;
  align-self: center;
} */

.heading-primary .hero-you {
  background-image: linear-gradient(to right, #ffc800, #088dfa);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  -webkit-text-fill-color: transparent;
}

.home .text {
  margin-bottom: 6.4rem;
}

.hero-btns {
  text-align: center;
  margin-top: 1rem;
}
</style>
