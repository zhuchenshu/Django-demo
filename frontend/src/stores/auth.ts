import { defineStore } from "pinia";

import { getMe, login, logout, User } from "../api/auth";

interface AuthState {
  token: string;
  user: User | null;
}

const TOKEN_KEY = "task_demo_token";

export const useAuthStore = defineStore("auth", {
  state: (): AuthState => ({
    token: localStorage.getItem(TOKEN_KEY) || "",
    user: null,
  }),
  actions: {
    async login(username: string, password: string) {
      const data = await login({ username, password });
      this.token = data.token;
      this.user = data.user;
      localStorage.setItem(TOKEN_KEY, data.token);
    },
    async loadMe() {
      if (!this.token) return;
      this.user = await getMe();
    },
    async logout() {
      try {
        await logout();
      } finally {
        this.clearSession();
      }
    },
    clearSession() {
      this.token = "";
      this.user = null;
      localStorage.removeItem(TOKEN_KEY);
    },
  },
});
