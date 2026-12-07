import type { ReactNode } from "react";
import { Link } from "react-router-dom";

export default function AuthShell({
  eyebrow,
  title,
  description,
  children,
  footer,
}: {
  eyebrow: string;
  title: string;
  description: string;
  children: ReactNode;
  footer?: ReactNode;
}) {
  return (
    <main className="min-h-screen bg-studio-paper lg:grid lg:grid-cols-[minmax(380px,0.9fr)_1.1fr]">
      <section className="flex min-h-screen flex-col px-6 py-7 sm:px-10 lg:px-14">
        <Link to="/login" className="brand-lockup" aria-label="HBDV 3D Studio">
          <span className="brand-mark">H</span>
          <span>
            <strong>HBDV</strong>
            <small>3D STUDIO</small>
          </span>
        </Link>
        <div className="mx-auto flex w-full max-w-[420px] flex-1 flex-col justify-center py-12">
          <div className="mb-8">
            <p className="eyebrow">{eyebrow}</p>
            <h1 className="mt-3 text-3xl font-semibold tracking-tight text-studio-ink sm:text-[2.15rem]">
              {title}
            </h1>
            <p className="mt-3 leading-6 text-studio-muted">{description}</p>
          </div>
          {children}
          {footer && <div className="mt-7 text-center text-sm text-studio-muted">{footer}</div>}
        </div>
        <p className="text-center text-xs text-studio-muted">
          HBDV 3D Studio · Acesso seguro à sua conta
        </p>
      </section>
      <aside className="auth-art hidden min-h-screen flex-col justify-between p-12 text-white lg:flex xl:p-16">
        <div className="relative z-10 max-w-md">
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-orange-200">
            Do parâmetro à peça
          </p>
          <h2 className="mt-5 text-4xl font-semibold leading-tight xl:text-5xl">
            Suas ideias,
            <br />
            em três dimensões.
          </h2>
          <p className="mt-5 max-w-sm leading-7 text-white/70">
            Um espaço de criação paramétrica, pensado para transformar projetos
            em objetos reais.
          </p>
        </div>
        <div className="relative z-10 flex items-end justify-between text-xs text-white/55">
          <span>Modelagem paramétrica</span>
          <span>HBDV · 3D STUDIO</span>
        </div>
        <div className="art-orbit orbit-one" />
        <div className="art-orbit orbit-two" />
        <div className="art-object" aria-hidden="true">
          <div className="art-object-top" />
          <div className="art-object-body" />
          <div className="art-object-base" />
        </div>
      </aside>
    </main>
  );
}
