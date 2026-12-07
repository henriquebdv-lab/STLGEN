import { useState } from "react";
import { useNavigate } from "react-router-dom";
import AuthShell from "../components/AuthShell";
import {
  AuthLink,
  Field,
  FormNotice,
  SubmitButton,
  useFormState,
} from "../components/AuthForm";
import { useAuth } from "../auth-context";

export default function RegisterPage() {
  const { signUp } = useAuth();
  const navigate = useNavigate();
  const { pending, error, submit } = useFormState();
  const [showPassword, setShowPassword] = useState(false);

  return (
    <AuthShell
      eyebrow="Comece a criar"
      title="Crie sua conta"
      description="Leva menos de um minuto para começar."
      footer={
        <>
          Já tem uma conta? <AuthLink to="/login">Entrar</AuthLink>
        </>
      }
    >
      <form
        className="space-y-4"
        onSubmit={(event) =>
          void submit(event, async (form) => {
            await signUp(
              String(form.get("name")),
              String(form.get("email")),
              String(form.get("password")),
            );
            navigate("/account", { replace: true });
          })
        }
      >
        {error && <FormNotice>{error}</FormNotice>}
        <Field
          name="name"
          label="Nome"
          type="text"
          autoComplete="name"
          placeholder="Como podemos chamar você?"
          required
          minLength={1}
          maxLength={120}
        />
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
          <label htmlFor="register-password" className="mb-2 block text-sm font-medium text-slate-700">
            Senha
          </label>
          <div className="relative">
            <input
              id="register-password"
              name="password"
              className="input-control pr-16"
              type={showPassword ? "text" : "password"}
              autoComplete="new-password"
              placeholder="Crie uma senha segura"
              required
              minLength={12}
              maxLength={128}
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
          <p className="mt-1.5 text-xs text-studio-muted">Use entre 12 e 128 caracteres.</p>
        </div>
        <SubmitButton pending={pending}>Criar conta gratuita</SubmitButton>
      </form>
      <p className="mt-5 text-center text-xs leading-5 text-studio-muted">
        Ao continuar, você concorda com os termos de uso e a política de
        privacidade do HBDV 3D Studio.
      </p>
    </AuthShell>
  );
}
