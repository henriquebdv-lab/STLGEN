import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { authApi } from "../../../api/client";
import AuthShell from "../components/AuthShell";
import {
  FormNotice,
  SubmitButton,
  useFormState,
} from "../components/AuthForm";

export default function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { pending, error, submit } = useFormState();
  const [complete, setComplete] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const token = searchParams.get("token") ?? "";

  return (
    <AuthShell
      eyebrow="Nova senha"
      title="Redefina sua senha"
      description="Escolha uma senha segura para proteger sua conta."
      footer={
        complete ? (
          <Link to="/login" className="font-semibold text-studio-ink underline underline-offset-4">
            Ir para o login
          </Link>
        ) : (
          <Link to="/login" className="font-semibold text-studio-ink underline underline-offset-4">
            Voltar ao login
          </Link>
        )
      }
    >
      {complete ? (
        <div className="space-y-5">
          <FormNotice success>
            Sua senha foi redefinida. Entre novamente com a nova senha.
          </FormNotice>
          <button className="button-primary" type="button" onClick={() => navigate("/login")}>
            Ir para o login
          </button>
        </div>
      ) : !token ? (
        <FormNotice>
          O link está incompleto. Solicite uma nova recuperação de senha.
        </FormNotice>
      ) : (
        <form
          className="space-y-5"
          onSubmit={(event) =>
            void submit(event, async (form) => {
              await authApi.resetPassword(token, String(form.get("password")));
              setComplete(true);
            })
          }
        >
          {error && <FormNotice>{error}</FormNotice>}
          <div>
            <label htmlFor="new-password" className="mb-2 block text-sm font-medium text-slate-700">
              Nova senha
            </label>
            <div className="relative">
              <input
                id="new-password"
                name="password"
                className="input-control pr-16"
                type={showPassword ? "text" : "password"}
                autoComplete="new-password"
                placeholder="Use pelo menos 12 caracteres"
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
          </div>
          <SubmitButton pending={pending}>Salvar nova senha</SubmitButton>
        </form>
      )}
    </AuthShell>
  );
}
