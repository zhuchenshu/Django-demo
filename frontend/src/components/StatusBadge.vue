<script setup lang="ts">
import type { TaskStatus } from "../api/tasks";

defineProps<{
  status: TaskStatus;
}>();

const statusText: Record<TaskStatus, string> = {
  todo: "待办",
  doing: "进行中",
  done: "已完成",
};
</script>

<template>
  <span class="status-badge" :class="`status-${status}`">{{ statusText[status] }}</span>
</template>
