import { useState } from "react";
import { authApi } from "../../../api/client";
import AuthShell from "../components/AuthShell";
import {
  AuthLink,
  Field,
  FormNotice,
  SubmitButton,
  useFormState,
} from "../components/AuthForm";

export default function ForgotPasswordPage() {
  const { pending, error, submit } = useFormState();
  const [sent, setSent] = useState(false);

  return (
    <AuthShell
      eyebrow="Recuperação de acesso"
      title="Esqueceu sua senha?"
      description="Informe o email da sua conta. Se ela existir, enviaremos um link para redefinir a senha."
      footer={
        <>
          Lembrou a senha? <AuthLink to="/login">Voltar ao login</AuthLink>
        </>
      }
    >
      <form
        className="space-y-5"
        onSubmit={(event) =>
          void submit(event, async (form) => {
            await authApi.requestPasswordReset(String(form.get("email")));
            setSent(true);
          })
        }
      >
        {error && <FormNotice>{error}</FormNotice>}
        {sent && (
          <FormNotice success>
            Se a conta existir, enviaremos instruções para redefinir a senha.
            Confira sua caixa de entrada e a pasta de spam.
          </FormNotice>
        )}
        <Field
          name="email"
          label="Email da conta"
          type="email"
          autoComplete="email"
          placeholder="voce@exemplo.com"
          required
          maxLength={320}
        />
        <SubmitButton pending={pending}>Enviar instruções</SubmitButton>
      </form>
    </AuthShell>
  );
}
