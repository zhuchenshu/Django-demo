import { http, Page } from "./http";

export interface Project {
  id: number;
  name: string;
  description: string;
  owner: number;
  owner_name: string;
  is_active: boolean;
  task_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectPayload {
  name: string;
  description: string;
}

export async function fetchProjects(params: { keyword?: string; is_active?: string } = {}) {
  const response = await http.get<Page<Project>>("/projects/", { params });
  return response.data;
}

export async function createProject(payload: ProjectPayload) {
  const response = await http.post<Project>("/projects/", payload);
  return response.data;
}
