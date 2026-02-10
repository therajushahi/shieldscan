"use client";

import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  ReactNode,
} from "react";
import { api, UserProfile, BillingStatus } from "./api";

interface AuthContextType {
  isAuthenticated: boolean;
  isLoading: boolean;
  user: UserProfile | null;
  billingStatus: BillingStatus | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName?: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshProfile: () => Promise<void>;
  refreshBilling: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [user, setUser] = useState<UserProfile | null>(null);
  const [billingStatus, setBillingStatus] = useState<BillingStatus | null>(null);

  const loadProfile = useCallback(async () => {
    try {
      const [profile, billing] = await Promise.all([
        api.getProfile(),
        api.getBillingStatus(),
      ]);
      setUser(profile);
      setBillingStatus(billing);
    } catch {
      // Token may be invalid
    }
  }, []);

  useEffect(() => {
    const authenticated = api.isAuthenticated();
    setIsAuthenticated(authenticated);
    if (authenticated) {
      loadProfile().finally(() => setIsLoading(false));
    } else {
      setIsLoading(false);
    }
  }, [loadProfile]);

  const login = async (email: string, password: string) => {
    await api.login(email, password);
    setIsAuthenticated(true);
    await loadProfile();
  };

  const register = async (email: string, password: string, fullName?: string) => {
    await api.register(email, password, fullName);
    await api.login(email, password);
    setIsAuthenticated(true);
    await loadProfile();
  };

  const logout = async () => {
    await api.logout();
    setIsAuthenticated(false);
    setUser(null);
    setBillingStatus(null);
  };

  const refreshProfile = async () => {
    await loadProfile();
  };

  const refreshBilling = async () => {
    try {
      const billing = await api.getBillingStatus();
      setBillingStatus(billing);
    } catch {
      // ignore
    }
  };

  return (
    <AuthContext.Provider
      value={{
        isAuthenticated,
        isLoading,
        user,
        billingStatus,
        login,
        register,
        logout,
        refreshProfile,
        refreshBilling,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
