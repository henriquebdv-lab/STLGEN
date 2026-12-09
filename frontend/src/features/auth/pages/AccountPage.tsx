import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ApiError } from "../../../api/client";
import { useAuth } from "../auth-context";

export default function AccountPage() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function handleSignOut() {
    setPending(true);
    setError("");
    try {
      await signOut();
      navigate("/login", { replace: true });
    } catch (caught) {
      setError(
        caught instanceof ApiError
          ? caught.message
          : "Não foi possível encerrar a sessão. Tente novamente.",
      );
    } finally {
      setPending(false);
    }
  }

  return (
    <main className="min-h-screen bg-studio-paper">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
          <div className="brand-lockup">
            <span className="brand-mark">H</span>
            <span>
              <strong>HBDV</strong>
              <small>3D STUDIO</small>
            </span>
          </div>
          <button
            type="button"
            className="button-secondary"
            onClick={() => void handleSignOut()}
            disabled={pending}
          >
            {pending ? "Encerrando…" : "Sair da conta"}
          </button>
        </div>
      </header>
      <section className="mx-auto max-w-6xl px-6 py-16">
        <p className="eyebrow">Conta autenticada</p>
        <h1 className="mt-3 text-3xl font-semibold tracking-tight text-studio-ink">
          Olá, {user?.name}.
        </h1>
        <p className="mt-3 text-studio-muted">
          Sua sessão está protegida e você entrou como {user?.email}.
        </p>
        {error && (
          <p role="alert" className="notice notice-error mt-6 max-w-lg">
            {error}
          </p>
        )}
        <div className="mt-10 max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-card">
          <p className="text-sm font-semibold text-studio-ink">HBDV 3D Studio</p>
          <p className="mt-2 text-sm leading-6 text-studio-muted">
            Sua conta está pronta. A autenticação foi concluída e este espaço será
            conectado às ferramentas de criação nas próximas fases.
          </p>
          <button
            type="button"
            className="button-primary mt-6"
            onClick={() => navigate("/studio/viewer")}
          >
            Abrir visualizador 3D
          </button>
          <button
            type="button"
            className="button-secondary mt-6 mr-3"
            onClick={() => navigate("/library")}
          >
            Meus Projetos e Presets
          </button>
        </div>
      </section>
    </main>
  );
}
