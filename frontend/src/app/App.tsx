import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import type { ReactNode } from "react";
import { useAuth } from "../features/auth/auth-context";
import AccountPage from "../features/auth/pages/AccountPage";
import ForgotPasswordPage from "../features/auth/pages/ForgotPasswordPage";
import LoginPage from "../features/auth/pages/LoginPage";
import RegisterPage from "../features/auth/pages/RegisterPage";
import ResetPasswordPage from "../features/auth/pages/ResetPasswordPage";

const StudioViewerPage = lazy(
  () => import("../features/viewer/StudioViewerPage"),
);
const ProjectsPage = lazy(
  () => import("../features/projects/ProjectsPage"),
);

function LoadingScreen({ message = "Verificando sua sessão…" }: { message?: string }) {
  return (
    <main className="grid min-h-screen place-items-center bg-studio-paper">
      <div className="flex items-center gap-3 text-sm font-medium text-studio-muted">
        <span className="spinner" aria-hidden="true" />
        {message}
      </div>
    </main>
  );
}

function ProtectedAccount() {
  const { user, isLoading } = useAuth();
  if (isLoading) return <LoadingScreen />;
  return user ? <AccountPage /> : <Navigate to="/login" replace />;
}

function ProtectedViewer() {
  const { user, isLoading } = useAuth();
  if (isLoading) return <LoadingScreen />;
  return user ? (
    <Suspense fallback={<LoadingScreen message="Carregando o visualizador 3D…" />}>
      <StudioViewerPage />
    </Suspense>
  ) : (
    <Navigate to="/login" replace />
  );
}

function ProtectedProjects() {
  const { user, isLoading } = useAuth();
  if (isLoading) return <LoadingScreen />;
  return user ? (
    <Suspense fallback={<LoadingScreen message="Carregando biblioteca…" />}>
      <ProjectsPage />
    </Suspense>
  ) : (
    <Navigate to="/login" replace />
  );
}

function GuestRoute({ children }: { children: ReactNode }) {
  const { user, isLoading } = useAuth();
  if (isLoading) return <LoadingScreen />;
  return user ? <Navigate to="/account" replace /> : children;
}

function SessionErrorScreen({
  message,
  onRetry,
}: {
  message: string;
  onRetry: () => void;
}) {
  return (
    <main className="grid min-h-screen place-items-center bg-studio-paper px-6">
      <section className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 shadow-card">
        <p className="eyebrow">Conexão indisponível</p>
        <h1 className="mt-3 text-2xl font-semibold text-studio-ink">
          Não foi possível verificar sua sessão
        </h1>
        <p role="alert" className="mt-3 text-sm leading-6 text-studio-muted">
          {message}
        </p>
        <button className="button-primary mt-6" type="button" onClick={onRetry}>
          Tentar novamente
        </button>
      </section>
    </main>
  );
}

export default function App() {
  const { loadError, isLoading, refreshUser } = useAuth();
  if (loadError && !isLoading) {
    return <SessionErrorScreen message={loadError} onRetry={() => void refreshUser()} />;
  }

  return (
    <Routes>
      <Route
        path="/login"
        element={
          <GuestRoute>
            <LoginPage />
          </GuestRoute>
        }
      />
      <Route
        path="/register"
        element={
          <GuestRoute>
            <RegisterPage />
          </GuestRoute>
        }
      />
      <Route
        path="/forgot-password"
        element={
          <GuestRoute>
            <ForgotPasswordPage />
          </GuestRoute>
        }
      />
      <Route
        path="/reset-password"
        element={
          <GuestRoute>
            <ResetPasswordPage />
          </GuestRoute>
        }
      />
      <Route path="/account" element={<ProtectedAccount />} />
      <Route path="/studio/viewer" element={<ProtectedViewer />} />
      <Route path="/library" element={<ProtectedProjects />} />
      <Route path="*" element={<Navigate to="/account" replace />} />
    </Routes>
  );
}
