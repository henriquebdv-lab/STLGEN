import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { ApiError, authApi, type StudioUser } from "../../api/client";

interface AuthContextValue {
  user: StudioUser | null;
  isLoading: boolean;
  loadError: string | null;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (name: string, email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<StudioUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const refreshUser = useCallback(async () => {
    setLoadError(null);
    setIsLoading(true);
    try {
      const response = await authApi.me();
      setUser(response.user);
    } catch (error) {
      setUser(null);
      if (!(error instanceof ApiError && error.status === 401)) {
        setLoadError(
          error instanceof ApiError
            ? error.message
            : "Não foi possível verificar sua sessão.",
        );
      }
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  const signIn = useCallback(async (email: string, password: string) => {
    const response = await authApi.login(email, password);
    setUser(response.user);
    setLoadError(null);
  }, []);

  const signUp = useCallback(
    async (name: string, email: string, password: string) => {
      const response = await authApi.register(name, email, password);
      setUser(response.user);
      setLoadError(null);
    },
    [],
  );

  const signOut = useCallback(async () => {
    await authApi.logout();
    setUser(null);
    setLoadError(null);
  }, []);

  const value = useMemo(
    () => ({ user, isLoading, loadError, signIn, signUp, signOut, refreshUser }),
    [user, isLoading, loadError, signIn, signUp, signOut, refreshUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth deve ser usado dentro de AuthProvider.");
  }
  return context;
}
