<template>
  <section class="profile">
    <div class="profile-bar">
      <div class="profile-bar-content">
        <!--
        <div class="profile-pic">
          <img src="@/assets/pp/30.gif" alt="Profile Picture" />
        </div>
        -->
        <div class="profile-text">
          <p class="profile-name">
            Somebody Somewhere
          </p>
          <p class="profile-address">
            User Type
          </p>
        </div>
      </div>
    </div>
  </section>
</template>

<script lang="ts">
import {onMounted} from 'vue';

export default {
  setup() {
    onMounted(() => {
      window.scrollTo(0, 0);
    });

    return;
  },
};
</script>

<style>
.profile {
  background-color: #212529;
}

/* Profile Bar */
.profile-bar {
  padding: 1.6rem 3.2rem;

  box-shadow: 0 0.8rem 1.2rem rgba(0, 0, 0, 0.2);
}

.profile-bar-content {
  max-width: 128rem;
  display: grid;
  grid-template-columns: 12.8rem auto;
  gap: 3.2rem;
  align-items: start;
}

.profile-pic {
  overflow: hidden;
  width: 12.8rem;
  height: 12.8rem;
  border-radius: 9999px;
}

.profile-pic img {
  display: block;
  width: 100%;
  transition: all 0.25s;
}

.profile-pic img:hover {
  transform: scale(1.1);
}

.profile-name {
  font-size: 7.4rem;
  font-weight: 500;
  line-height: 1;
  margin-bottom: 0.8rem;
}

.profile-address {
  font-size: 3rem;
  font-weight: 400;
  line-height: 1.4;
  color: #adb5bd;
}

.container.profile-gallery {
  padding: 4.8rem 3.2rem;
}
</style>
