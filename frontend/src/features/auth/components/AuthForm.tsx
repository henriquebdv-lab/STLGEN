import {
  useState,
  type FormEvent,
  type InputHTMLAttributes,
  type ReactNode,
} from "react";
import { Link } from "react-router-dom";
import { ApiError } from "../../../api/client";

export function Field({
  label,
  hint,
  ...props
}: InputHTMLAttributes<HTMLInputElement> & { label: string; hint?: string }) {
  return (
    <label className="block">
      <span className="mb-2 block text-sm font-medium text-slate-700">{label}</span>
      <input className="input-control" {...props} />
      {hint && <span className="mt-1.5 block text-xs text-studio-muted">{hint}</span>}
    </label>
  );
}

export function FormNotice({
  children,
  success = false,
}: {
  children: ReactNode;
  success?: boolean;
}) {
  return (
    <div
      role={success ? "status" : "alert"}
      className={success ? "notice notice-success" : "notice notice-error"}
    >
      {children}
    </div>
  );
}

export function SubmitButton({
  children,
  pending,
}: {
  children: ReactNode;
  pending: boolean;
}) {
  return (
    <button className="button-primary" type="submit" disabled={pending}>
      {pending ? <span className="spinner spinner-light" aria-hidden="true" /> : children}
      {pending && "Aguarde…"}
    </button>
  );
}

export function useFormState() {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function submit(
    event: FormEvent<HTMLFormElement>,
    action: (form: FormData) => Promise<void>,
  ) {
    event.preventDefault();
    setPending(true);
    setError("");
    try {
      await action(new FormData(event.currentTarget));
    } catch (caught) {
      setError(
        caught instanceof ApiError
          ? caught.message
          : "Não foi possível concluir a solicitação. Tente novamente.",
      );
    } finally {
      setPending(false);
    }
  }

  return { pending, error, submit };
}

export function AuthDivider() {
  return (
    <div className="my-6 flex items-center gap-4 text-[11px] font-medium uppercase tracking-[0.16em] text-slate-400">
      <span className="h-px flex-1 bg-slate-200" />
      acesso protegido
      <span className="h-px flex-1 bg-slate-200" />
    </div>
  );
}

export function AuthLink({ to, children }: { to: string; children: ReactNode }) {
  return (
    <Link
      to={to}
      className="font-semibold text-studio-ink underline decoration-studio-accent/60 underline-offset-4 transition hover:text-studio-accent"
    >
      {children}
    </Link>
  );
}
