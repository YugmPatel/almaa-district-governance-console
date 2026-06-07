import { createContext, ReactNode, useContext, useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import { RoleType, User } from "../types";

interface AuthValue {
  user: User | null;
  users: User[];
  loading: boolean;
  selectUser: (userId: string) => void;
  role: RoleType | null;
  isDistrictAdmin: boolean;
  canMutate: boolean;
}

const AuthContext = createContext<AuthValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [users, setUsers] = useState<User[]>([]);
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api<User[]>("/api/mock-users")
      .then((data) => {
        setUsers(data);
        const stored = localStorage.getItem("almaa_user_id");
        if (stored) setUser(data.find((item) => item.id === stored) ?? null);
      })
      .finally(() => setLoading(false));
  }, []);

  const selectUser = (userId: string) => {
    const selected = users.find((item) => item.id === userId) ?? null;
    setUser(selected);
    if (selected) localStorage.setItem("almaa_user_id", selected.id);
    else localStorage.removeItem("almaa_user_id");
  };

  const value = useMemo<AuthValue>(() => {
    const role = user?.roles?.[0]?.role_type ?? null;
    return {
      user,
      users,
      loading,
      selectUser,
      role,
      isDistrictAdmin: role === "district_admin",
      canMutate: role === "district_admin",
    };
  }, [user, users, loading]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
}

