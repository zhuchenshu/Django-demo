import { http } from "./http";

export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
}

export interface LoginPayload {
  username: string;
  password: string;
}

export async function login(payload: LoginPayload) {
  const response = await http.post<{ token: string; user: User }>("/auth/login/", payload);
  return response.data;
}

export async function logout() {
  await http.post("/auth/logout/");
}

export async function getMe() {
  const response = await http.get<User>("/auth/me/");
  return response.data;
}
