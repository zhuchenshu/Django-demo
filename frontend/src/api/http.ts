import axios, { AxiosError } from "axios";

import { useAuthStore } from "../stores/auth";

export interface Page<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export const http = axios.create({
  baseURL: "/api",
  timeout: 8000,
});

http.interceptors.request.use((config) => {
  const auth = useAuthStore();
  if (auth.token) {
    config.headers.Authorization = `Token ${auth.token}`;
  }
  return config;
});

http.interceptors.response.use(
  (response) => response,
  (error: AxiosError<{ detail?: string }>) => {
    if (error.response?.status === 401) {
      const auth = useAuthStore();
      auth.clearSession();
    }
    return Promise.reject(error);
  },
);

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data = error.response?.data as { detail?: string; non_field_errors?: string[] } | undefined;
    return data?.detail || data?.non_field_errors?.[0] || error.message || "请求失败";
  }
  return "请求失败";
}
