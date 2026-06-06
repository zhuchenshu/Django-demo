<script setup lang="ts">
import { computed, ref } from "vue";
import { useRouter } from "vue-router";
import { LogIn } from "lucide-vue-next";

import { getErrorMessage } from "../api/http";
import { useAuthStore } from "../stores/auth";

const router = useRouter();
const auth = useAuthStore();

const username = ref("demo");
const password = ref("");
const loading = ref(false);
const error = ref("");

const canSubmit = computed(() => username.value.trim() && password.value.trim() && !loading.value);

async function handleSubmit() {
  if (!canSubmit.value) return;
  loading.value = true;
  error.value = "";
  try {
    await auth.login(username.value.trim(), password.value);
    router.push({ name: "workspace" });
  } catch (err) {
    error.value = getErrorMessage(err);
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <main class="login-shell">
    <section class="login-panel">
      <div>
        <p class="eyebrow">Django + Vue + MySQL</p>
        <h1>任务协同管理 Demo</h1>
        <p class="login-copy">用一个小而完整的项目学习接口对接、权限控制、分页筛选和数据库运维。</p>
      </div>

      <form class="login-form" @submit.prevent="handleSubmit">
        <label>
          用户名
          <input v-model="username" autocomplete="username" />
        </label>
        <label>
          密码
          <input v-model="password" type="password" autocomplete="current-password" />
        </label>
        <p v-if="error" class="error-text">{{ error }}</p>
        <button class="primary-button" :disabled="!canSubmit">
          <LogIn :size="18" />
          {{ loading ? "登录中" : "登录" }}
        </button>
      </form>
    </section>
  </main>
</template>
