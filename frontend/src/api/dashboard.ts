import { http } from "./http";

export interface DashboardStats {
  project_count: number;
  task_count: number;
  todo_count: number;
  doing_count: number;
  done_count: number;
}

export async function fetchDashboardStats() {
  const response = await http.get<DashboardStats>("/dashboard/stats/");
  return response.data;
}
