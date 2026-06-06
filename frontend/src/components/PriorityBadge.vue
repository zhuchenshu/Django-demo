<script setup lang="ts">
import type { TaskPriority } from "../api/tasks";

defineProps<{
  priority: TaskPriority;
}>();

const priorityText: Record<TaskPriority, string> = {
  low: "低",
  medium: "中",
  high: "高",
};
</script>

<template>
  <span class="priority-badge" :class="`priority-${priority}`">{{ priorityText[priority] }}</span>
</template>
