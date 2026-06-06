<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { Check, LogOut, Plus, RefreshCw, Search, Trash2 } from "lucide-vue-next";

import { fetchDashboardStats, type DashboardStats } from "../api/dashboard";
import { getErrorMessage, type Page } from "../api/http";
import { createProject, fetchProjects, type Project } from "../api/projects";
import {
  createTask,
  deleteTask,
  fetchTasks,
  updateTask,
  type Task,
  type TaskPayload,
  type TaskPriority,
  type TaskStatus,
} from "../api/tasks";
import PriorityBadge from "../components/PriorityBadge.vue";
import StatusBadge from "../components/StatusBadge.vue";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();

const projects = ref<Project[]>([]);
const taskPage = ref<Page<Task> | null>(null);
const stats = ref<DashboardStats | null>(null);
const selectedTask = ref<Task | null>(null);
const loading = ref(false);
const saving = ref(false);
const error = ref("");

const filters = reactive({
  project: "" as number | "",
  status: "" as TaskStatus | "",
  priority: "" as TaskPriority | "",
  keyword: "",
  page: 1,
});

const projectForm = reactive({
  name: "",
  description: "",
});

const taskForm = reactive<TaskPayload>({
  project: 0,
  title: "",
  description: "",
  status: "todo",
  priority: "medium",
  due_date: null,
});

const totalPages = computed(() => {
  if (!taskPage.value) return 1;
  return Math.max(Math.ceil(taskPage.value.count / 10), 1);
});

async function loadAll() {
  loading.value = true;
  error.value = "";
  try {
    const [projectData, taskData, statData] = await Promise.all([
      fetchProjects(),
      fetchTasks(filters),
      fetchDashboardStats(),
    ]);
    projects.value = projectData.results;
    taskPage.value = taskData;
    stats.value = statData;
    if (!taskForm.project && projects.value.length) {
      taskForm.project = projects.value[0].id;
    }
    if (!selectedTask.value && taskData.results.length) {
      selectedTask.value = taskData.results[0];
    }
  } catch (err) {
    error.value = getErrorMessage(err);
  } finally {
    loading.value = false;
  }
}

async function reloadTasks(page = 1) {
  filters.page = page;
  loading.value = true;
  error.value = "";
  try {
    taskPage.value = await fetchTasks(filters);
    stats.value = await fetchDashboardStats();
    selectedTask.value = taskPage.value.results[0] || null;
  } catch (err) {
    error.value = getErrorMessage(err);
  } finally {
    loading.value = false;
  }
}

async function handleCreateProject() {
  if (!projectForm.name.trim()) return;
  saving.value = true;
  error.value = "";
  try {
    const project = await createProject({
      name: projectForm.name.trim(),
      description: projectForm.description.trim(),
    });
    projectForm.name = "";
    projectForm.description = "";
    projects.value = [project, ...projects.value];
    taskForm.project = project.id;
    await loadAll();
  } catch (err) {
    error.value = getErrorMessage(err);
  } finally {
    saving.value = false;
  }
}

async function handleCreateTask() {
  if (!taskForm.project || !taskForm.title.trim()) return;
  saving.value = true;
  error.value = "";
  try {
    await createTask({
      ...taskForm,
      title: taskForm.title.trim(),
      description: taskForm.description.trim(),
    });
    taskForm.title = "";
    taskForm.description = "";
    taskForm.status = "todo";
    taskForm.priority = "medium";
    taskForm.due_date = null;
    await reloadTasks(1);
  } catch (err) {
    error.value = getErrorMessage(err);
  } finally {
    saving.value = false;
  }
}

async function handleStatusChange(task: Task, status: TaskStatus) {
  error.value = "";
  try {
    const updated = await updateTask(task.id, { status });
    if (selectedTask.value?.id === task.id) selectedTask.value = updated;
    await reloadTasks(filters.page);
  } catch (err) {
    error.value = getErrorMessage(err);
  }
}

async function handleDeleteTask(task: Task) {
  error.value = "";
  try {
    await deleteTask(task.id);
    await reloadTasks(filters.page);
  } catch (err) {
    error.value = getErrorMessage(err);
  }
}

function toggleProjectFilter(projectId: number) {
  filters.project = filters.project === projectId ? "" : projectId;
  reloadTasks(1);
}

async function handleLogout() {
  await auth.logout();
  window.location.href = "/login";
}

onMounted(loadAll);
</script>

<template>
  <main class="workspace">
    <header class="topbar">
      <div>
        <p class="eyebrow">Task Ops Demo</p>
        <h1>任务协同工作台</h1>
      </div>
      <div class="topbar-actions">
        <span class="user-chip">{{ auth.user?.username || "demo" }}</span>
        <button class="icon-button" title="刷新" @click="loadAll">
          <RefreshCw :size="18" />
        </button>
        <button class="icon-button" title="退出登录" @click="handleLogout">
          <LogOut :size="18" />
        </button>
      </div>
    </header>

    <section class="stats-grid">
      <div class="metric">
        <span>项目</span>
        <strong>{{ stats?.project_count ?? "-" }}</strong>
      </div>
      <div class="metric">
        <span>任务</span>
        <strong>{{ stats?.task_count ?? "-" }}</strong>
      </div>
      <div class="metric">
        <span>待办</span>
        <strong>{{ stats?.todo_count ?? "-" }}</strong>
      </div>
      <div class="metric">
        <span>进行中</span>
        <strong>{{ stats?.doing_count ?? "-" }}</strong>
      </div>
      <div class="metric">
        <span>已完成</span>
        <strong>{{ stats?.done_count ?? "-" }}</strong>
      </div>
    </section>

    <p v-if="error" class="error-banner">{{ error }}</p>

    <section class="workspace-grid">
      <aside class="side-panel">
        <section class="panel-section">
          <div class="section-title">
            <h2>新建项目</h2>
          </div>
          <form class="stack-form" @submit.prevent="handleCreateProject">
            <input v-model="projectForm.name" placeholder="项目名称" />
            <textarea v-model="projectForm.description" placeholder="项目说明"></textarea>
            <button class="primary-button" :disabled="saving || !projectForm.name.trim()">
              <Plus :size="18" />
              创建项目
            </button>
          </form>
        </section>

        <section class="panel-section">
          <div class="section-title">
            <h2>新建任务</h2>
          </div>
          <form class="stack-form" @submit.prevent="handleCreateTask">
            <select v-model.number="taskForm.project">
              <option disabled :value="0">选择项目</option>
              <option v-for="project in projects" :key="project.id" :value="project.id">
                {{ project.name }}
              </option>
            </select>
            <input v-model="taskForm.title" placeholder="任务标题" />
            <textarea v-model="taskForm.description" placeholder="任务描述"></textarea>
            <div class="form-row">
              <select v-model="taskForm.status">
                <option value="todo">待办</option>
                <option value="doing">进行中</option>
                <option value="done">已完成</option>
              </select>
              <select v-model="taskForm.priority">
                <option value="low">低</option>
                <option value="medium">中</option>
                <option value="high">高</option>
              </select>
            </div>
            <input v-model="taskForm.due_date" type="date" />
            <button class="primary-button" :disabled="saving || !taskForm.project || !taskForm.title.trim()">
              <Plus :size="18" />
              创建任务
            </button>
          </form>
        </section>

        <section class="panel-section">
          <div class="section-title">
            <h2>项目</h2>
          </div>
          <div class="project-list">
            <button
              v-for="project in projects"
              :key="project.id"
              class="project-item"
              :class="{ active: filters.project === project.id }"
              @click="toggleProjectFilter(project.id)"
            >
              <span>{{ project.name }}</span>
              <small>{{ project.task_count }} 个任务</small>
            </button>
          </div>
        </section>
      </aside>

      <section class="main-panel">
        <div class="filters">
          <label class="search-box">
            <Search :size="18" />
            <input v-model="filters.keyword" placeholder="搜索任务标题或描述" @keyup.enter="reloadTasks(1)" />
          </label>
          <select v-model="filters.status" @change="reloadTasks(1)">
            <option value="">全部状态</option>
            <option value="todo">待办</option>
            <option value="doing">进行中</option>
            <option value="done">已完成</option>
          </select>
          <select v-model="filters.priority" @change="reloadTasks(1)">
            <option value="">全部优先级</option>
            <option value="low">低</option>
            <option value="medium">中</option>
            <option value="high">高</option>
          </select>
          <button class="secondary-button" @click="reloadTasks(1)">
            <Search :size="18" />
            筛选
          </button>
        </div>

        <div class="content-grid">
          <section class="task-table-wrap">
            <div class="table-header">
              <h2>任务列表</h2>
              <span>{{ taskPage?.count ?? 0 }} 条</span>
            </div>
            <div v-if="loading" class="empty-state">加载中...</div>
            <div v-else-if="!taskPage?.results.length" class="empty-state">暂无任务</div>
            <table v-else class="task-table">
              <thead>
                <tr>
                  <th>标题</th>
                  <th>项目</th>
                  <th>状态</th>
                  <th>优先级</th>
                  <th>截止</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="task in taskPage.results"
                  :key="task.id"
                  :class="{ selected: selectedTask?.id === task.id }"
                  @click="selectedTask = task"
                >
                  <td>
                    <strong>{{ task.title }}</strong>
                    <small>{{ task.assignee_name || "未分配" }}</small>
                  </td>
                  <td>{{ task.project_name }}</td>
                  <td><StatusBadge :status="task.status" /></td>
                  <td><PriorityBadge :priority="task.priority" /></td>
                  <td>{{ task.due_date || "-" }}</td>
                  <td>
                    <div class="table-actions">
                      <button title="标记完成" @click.stop="handleStatusChange(task, 'done')">
                        <Check :size="16" />
                      </button>
                      <button title="删除" @click.stop="handleDeleteTask(task)">
                        <Trash2 :size="16" />
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>

            <div class="pagination">
              <button :disabled="filters.page <= 1" @click="reloadTasks(filters.page - 1)">上一页</button>
              <span>{{ filters.page }} / {{ totalPages }}</span>
              <button :disabled="filters.page >= totalPages" @click="reloadTasks(filters.page + 1)">下一页</button>
            </div>
          </section>

          <aside class="detail-panel">
            <template v-if="selectedTask">
              <div class="detail-title">
                <h2>{{ selectedTask.title }}</h2>
                <StatusBadge :status="selectedTask.status" />
              </div>
              <p>{{ selectedTask.description || "暂无描述" }}</p>
              <dl>
                <div>
                  <dt>项目</dt>
                  <dd>{{ selectedTask.project_name }}</dd>
                </div>
                <div>
                  <dt>优先级</dt>
                  <dd><PriorityBadge :priority="selectedTask.priority" /></dd>
                </div>
                <div>
                  <dt>负责人</dt>
                  <dd>{{ selectedTask.assignee_name || "-" }}</dd>
                </div>
                <div>
                  <dt>截止日期</dt>
                  <dd>{{ selectedTask.due_date || "-" }}</dd>
                </div>
              </dl>
              <div class="status-switch">
                <button @click="handleStatusChange(selectedTask, 'todo')">待办</button>
                <button @click="handleStatusChange(selectedTask, 'doing')">进行中</button>
                <button @click="handleStatusChange(selectedTask, 'done')">已完成</button>
              </div>
            </template>
            <div v-else class="empty-state">选择一个任务查看详情</div>
          </aside>
        </div>
      </section>
    </section>
  </main>
</template>
