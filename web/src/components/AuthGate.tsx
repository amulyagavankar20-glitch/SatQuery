import { useEffect, useState, type FormEvent, type ReactNode } from "react";

import { apiUrl, login, register } from "@/lib/api";

export function AuthGate({ children }: { children: ReactNode }) {
  const [checking, setChecking] = useState(true);
  const [required, setRequired] = useState(false);
  const [registering, setRegistering] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    fetch(apiUrl("/api/v1/auth/me"), { credentials: "same-origin" })
      .then(async (response) => {
        if (active) setRequired(response.status === 401);
        if (!response.ok && response.status !== 401) throw new Error("Authentication service is unavailable.");
      })
      .catch((reason: unknown) => {
        if (active) setError(reason instanceof Error ? reason.message : "Authentication service is unavailable.");
      })
      .finally(() => { if (active) setChecking(false); });
    return () => { active = false; };
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    try {
      if (registering) await register(email, password);
      await login(email, password);
      window.location.reload();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Authentication failed.");
    }
  }

  if (checking) return <div className="grid min-h-dvh place-items-center text-sm text-mute">Checking session…</div>;
  if (!required) return <>{children}</>;

  return (
    <main className="grid min-h-dvh place-items-center px-6 py-12">
      <form onSubmit={submit} className="sq-glass w-full max-w-md rounded-2xl p-7">
        <p className="font-mono text-xs tracking-widest text-primary">SATQUERY // ACCESS</p>
        <h1 className="mt-4 text-2xl font-medium text-ink">{registering ? "Create an account" : "Sign in"}</h1>
        <p className="mt-2 text-sm text-mute">Sign in to upload imagery and access your analysis jobs.</p>
        <label className="mt-6 block text-sm text-ink">Email
          <input required type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} className="mt-2 block w-full rounded-lg border border-border bg-ground px-3 py-2" />
        </label>
        <label className="mt-4 block text-sm text-ink">Password
          <input required minLength={8} type="password" autoComplete={registering ? "new-password" : "current-password"} value={password} onChange={(e) => setPassword(e.target.value)} className="mt-2 block w-full rounded-lg border border-border bg-ground px-3 py-2" />
        </label>
        {error && <p role="alert" className="mt-4 text-sm text-destructive">{error}</p>}
        <button type="submit" className="mt-6 w-full rounded-lg bg-primary px-4 py-2.5 font-medium text-primary-foreground">
          {registering ? "Create account" : "Sign in"}
        </button>
        <button type="button" onClick={() => { setRegistering(!registering); setError(""); }} className="mt-4 w-full text-sm text-mute underline">
          {registering ? "Already have an account? Sign in" : "Create an account"}
        </button>
      </form>
    </main>
  );
}
