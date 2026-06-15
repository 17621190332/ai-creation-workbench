"use client";

import { createContext, useContext, useEffect, type ReactNode } from "react";
import { create } from "zustand";
import type { User } from "@/types/api";
import {
  getStoredToken,
  getStoredUser,
  setStoredToken,
  setStoredUser,
  clearAuth,
} from "@/lib/auth";

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (user: User) => void;
  logout: () => void;
  updateUser: (user: Partial<User>) => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isAuthenticated: false,
  isLoading: true,

  login: (user: User) => {
    const token = user.token;
    setStoredToken(token);
    setStoredUser(user);
    set({ user, token, isAuthenticated: true });
  },

  logout: () => {
    clearAuth();
    set({ user: null, token: null, isAuthenticated: false });
  },

  updateUser: (userData: Partial<User>) => {
    set((state) => {
      if (!state.user) return state;
      const updated = { ...state.user, ...userData };
      setStoredUser(updated);
      return { user: updated };
    });
  },
}));

// AuthProvider 用于初始化认证状态
const AuthContext = createContext<{ isLoading: boolean }>({ isLoading: true });

export function AuthProvider({ children }: { children: ReactNode }) {
  const { login, logout, isLoading } = useAuthStore();

  useEffect(() => {
    const token = getStoredToken();
    const user = getStoredUser();

    if (token && user) {
      login(user);
    } else {
      useAuthStore.setState({ isLoading: false });
    }
  }, [login]);

  useEffect(() => {
    const handleLogout = () => {
      logout();
    };
    window.addEventListener("auth:logout", handleLogout);
    return () => window.removeEventListener("auth:logout", handleLogout);
  }, [logout]);

  return (
    <AuthContext.Provider value={{ isLoading }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
