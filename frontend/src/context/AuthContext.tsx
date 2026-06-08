import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api, ApiIdentity } from "../api/client";
import { RoleType, User } from "../types";

interface IdentityContext extends ApiIdentity {
  key: string;
  user: User;
}

interface AuthValue {
  user: User | null;
  users: User[];
  identities: IdentityContext[];
  identity: IdentityContext | null;
  loading: boolean;
  identityError: string | null;
  selectIdentity: (key: string) => void;
  reloadIdentities: () => Promise<void>;
  role: RoleType | null;
  isDistrictAdmin: boolean;
  canMutate: boolean;
}

const AuthContext = createContext<AuthValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [users, setUsers] = useState<User[]>([]);
  const [selectedKey, setSelectedKey] = useState(
    () => localStorage.getItem("almaa_identity_context") ?? "",
  );
  const [loading, setLoading] = useState(true);
  const [identityError, setIdentityError] = useState<string | null>(null);

  const reloadIdentities = useCallback(async () => {
    try {
      setIdentityError(null);
      setUsers(await api<User[]>("/api/mock-users"));
    } catch (error) {
      setUsers([]);
      setIdentityError(error instanceof Error ? error.message : "Unable to load role contexts");
      throw error;
    }
  }, []);

  useEffect(() => {
    reloadIdentities()
      .catch(() => undefined)
      .finally(() => setLoading(false));
  }, [reloadIdentities]);

  const identities = useMemo<IdentityContext[]>(
    () => users.flatMap((user) => {
      const roleTypes = [...new Set((user.roles ?? []).map((role) => role.role_type))];
      return roleTypes.map((role) => ({
        key: `${user.id}:${role}`,
        userId: user.id,
        role,
        user,
      }));
    }),
    [users],
  );

  useEffect(() => {
    if (!identities.length || identities.some((item) => item.key === selectedKey)) return;
    const legacyUserId = localStorage.getItem("almaa_user_id");
    const legacyIdentity = identities.find((item) => item.userId === legacyUserId);
    if (legacyIdentity) setSelectedKey(legacyIdentity.key);
  }, [identities, selectedKey]);

  const selectIdentity = (key: string) => {
    const selected = identities.find((item) => item.key === key) ?? null;
    setSelectedKey(selected?.key ?? "");
    if (selected) {
      localStorage.setItem("almaa_identity_context", selected.key);
      localStorage.setItem("almaa_user_id", selected.userId);
    } else {
      localStorage.removeItem("almaa_identity_context");
      localStorage.removeItem("almaa_user_id");
    }
  };

  const value = useMemo<AuthValue>(() => {
    const identity = identities.find((item) => item.key === selectedKey) ?? null;
    const role = identity?.role ?? null;
    return {
      user: identity?.user ?? null,
      users,
      identities,
      identity,
      loading,
      identityError,
      selectIdentity,
      reloadIdentities,
      role,
      isDistrictAdmin: role === "district_admin",
      canMutate: role === "district_admin",
    };
  }, [identities, identityError, loading, reloadIdentities, selectedKey, users]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
}
