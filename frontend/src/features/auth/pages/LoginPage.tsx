import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import AuthShell from "../components/AuthShell";
import {
  AuthDivider,
  AuthLink,
  Field,
  FormNotice,
  SubmitButton,
  useFormState,
} from "../components/AuthForm";
import { useAuth } from "../auth-context";

export default function LoginPage() {
  const { signIn } = useAuth();
  const navigate = useNavigate();
  const { pending, error, submit } = useFormState();
  const [showPassword, setShowPassword] = useState(false);

  return (
    <AuthShell
      eyebrow="Bem-vindo de volta"
      title="Entre na sua conta"
      description="Acesse seus projetos e continue criando."
      footer={
        <>
          Ainda não tem uma conta? <AuthLink to="/register">Criar conta</AuthLink>
        </>
      }
    >
      <form
        className="space-y-5"
        onSubmit={(event) =>
          void submit(event, async (form) => {
            await signIn(String(form.get("email")), String(form.get("password")));
            navigate("/account", { replace: true });
          })
        }
      >
        {error && <FormNotice>{error}</FormNotice>}
        <Field
          name="email"
          label="Email"
          type="email"
          autoComplete="email"
          placeholder="voce@exemplo.com"
          required
          maxLength={320}
        />
        <div>
          <div className="mb-2 flex items-center justify-between">
            <label htmlFor="login-password" className="text-sm font-medium text-slate-700">
              Senha
            </label>
            <Link to="/forgot-password" className="text-xs font-semibold text-studio-accent hover:underline">
              Esqueceu a senha?
            </Link>
          </div>
          <div className="relative">
            <input
              id="login-password"
              name="password"
              className="input-control pr-16"
              type={showPassword ? "text" : "password"}
              autoComplete="current-password"
              placeholder="Sua senha"
              required
            />
            <button
              className="password-toggle"
              type="button"
              onClick={() => setShowPassword((value) => !value)}
              aria-label={showPassword ? "Ocultar senha" : "Mostrar senha"}
            >
              {showPassword ? "Ocultar" : "Mostrar"}
            </button>
          </div>
        </div>
        <SubmitButton pending={pending}>Entrar na plataforma</SubmitButton>
      </form>
      <AuthDivider />
      <p className="text-center text-xs leading-5 text-studio-muted">
        Ao entrar, você concorda com os termos de uso e a política de privacidade
        do HBDV 3D Studio.
      </p>
    </AuthShell>
  );
}
