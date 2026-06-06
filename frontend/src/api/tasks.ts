import { http, Page } from "./http";

export type TaskStatus = "todo" | "doing" | "done";
export type TaskPriority = "low" | "medium" | "high";

export interface Task {
  id: number;
  project: number;
  project_name: string;
  title: string;
  description: string;
  status: TaskStatus;
  priority: TaskPriority;
  assignee: number | null;
  assignee_name: string | null;
  due_date: string | null;
  created_at: string;
  updated_at: string;
}

export interface TaskPayload {
  project: number;
  title: string;
  description: string;
  status: TaskStatus;
  priority: TaskPriority;
  due_date: string | null;
}

export interface TaskFilters {
  page?: number;
  project?: number | "";
  status?: TaskStatus | "";
  priority?: TaskPriority | "";
  keyword?: string;
}

export async function fetchTasks(params: TaskFilters = {}) {
  const response = await http.get<Page<Task>>("/tasks/", { params });
  return response.data;
}

export async function createTask(payload: TaskPayload) {
  const response = await http.post<Task>("/tasks/", payload);
  return response.data;
}

export async function updateTask(id: number, payload: Partial<TaskPayload>) {
  const response = await http.patch<Task>(`/tasks/${id}/`, payload);
  return response.data;
}

export async function deleteTask(id: number) {
  await http.delete(`/tasks/${id}/`);
}
