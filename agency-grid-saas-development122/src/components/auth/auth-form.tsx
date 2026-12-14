"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft, ArrowUpRight, LockKeyhole, Mail, UserRound } from "lucide-react";
import { brand } from "@/config/brand";
import { createClient } from "@/lib/supabase/client";
import { Logo } from "@/components/logo";
import { MagneticButton } from "@/components/motion";

export type AuthMode = "login" | "signup" | "forgot";

export function AuthForm({ mode }: { mode: AuthMode }) {
  const router = useRouter();
  const supabase = createClient();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setBusy(true);
    setError("");
    setMessage("");
    if (!supabase) {
      const response = await fetch("/api/auth/demo", { method: "POST" });
      if (response.ok) {
        router.push(mode === "signup" ? "/onboarding" : "/dashboard");
        router.refresh();
      }
      setBusy(false);
      return;
    }
    const origin = window.location.origin;
    if (mode === "login") {
      const { error: authError } = await supabase.auth.signInWithPassword({ email, password });
      if (authError) setError(authError.message);
      else { router.push("/dashboard"); router.refresh(); }
    } else if (mode === "signup") {
      const { error: authError } = await supabase.auth.signUp({
        email,
        password,
        options: { data: { full_name: fullName }, emailRedirectTo: `${origin}/auth/callback?next=/onboarding` },
      });
      if (authError) setError(authError.message);
      else {
        setMessage("Check your inbox to confirm your email. We’ll take you to your workspace right after.");
        const { data } = await supabase.auth.getSession();
        if (data.session) { router.push("/onboarding"); router.refresh(); }
      }
    } else {
      const { error: authError } = await supabase.auth.resetPasswordForEmail(email, { redirectTo: `${origin}/auth/callback?next=/login` });
      if (authError) setError(authError.message);
      else setMessage("If there’s an account for that email, a reset link is on the way.");
    }
    setBusy(false);
  };

  const signInWithGoogle = async () => {
    if (!supabase) {
      setError("Connect Supabase to enable Google sign in. Preview mode is available below.");
      return;
    }
    setBusy(true);
    const { error: authError } = await supabase.auth.signInWithOAuth({
      provider: "google",
      options: { redirectTo: `${window.location.origin}/auth/callback?next=/dashboard` },
    });
    if (authError) { setError(authError.message); setBusy(false); }
  };

  const signInDemo = async () => {
    setBusy(true);
    await fetch("/api/auth/demo", { method: "POST" });
    router.push(mode === "signup" ? "/onboarding" : "/dashboard");
    router.refresh();
  };

  const title = mode === "login" ? "Welcome back." : mode === "signup" ? "Make your next move clearer." : "Let’s get you back in.";
  const subtitle = mode === "login" ? "Sign in to your Agency Grid workspace." : mode === "signup" ? "Start with the numbers. Leave the noise behind." : "Enter your email and we’ll send a secure reset link.";

  return (
    <main className="relative grid min-h-screen overflow-hidden bg-white lg:grid-cols-[1fr_.94fr]">
      <div className="absolute inset-y-0 left-0 hidden w-[56%] opacity-60 lg:block"><div className="site-grid h-full" /></div>
      <section className="relative z-10 flex min-h-screen flex-col px-6 py-7 sm:px-10 lg:px-14">
        <Link href="/" className="w-fit" aria-label="Agency Grid home"><Logo /></Link>
        <div className="mx-auto my-auto w-full max-w-[390px] py-16">
          <Link href="/" className="mb-9 inline-flex items-center gap-2 text-xs font-medium text-muted transition hover:text-ink"><ArrowLeft size={14} /> Back to home</Link>
          <p className="eyebrow text-muted">{mode === "login" ? "Your workspace" : mode === "signup" ? "A clearer way to grow" : "Account recovery"}</p>
          <h1 className="mt-4 text-4xl font-medium leading-[.98] tracking-[-.065em]">{title}</h1>
          <p className="mt-4 text-sm leading-6 text-muted">{subtitle}</p>

          {mode !== "forgot" && (
            <button onClick={signInWithGoogle} disabled={busy} className="mt-8 flex w-full items-center justify-center gap-3 rounded-full border border-line bg-white px-5 py-3.5 text-sm font-semibold transition hover:border-ink hover:bg-soft disabled:opacity-60">
              <span className="grid h-5 w-5 place-items-center rounded-full border border-line text-[11px] font-bold">G</span> Continue with Google
            </button>
          )}
          {mode !== "forgot" && <div className="my-6 flex items-center gap-3 text-[10px] uppercase tracking-[.16em] text-[#a1a19c]"><span className="h-px flex-1 bg-line" /> or continue with email <span className="h-px flex-1 bg-line" /></div>}

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === "signup" && (
              <label className="block">
                <span className="mb-2 block text-xs font-medium">Full name</span>
                <span className="flex items-center gap-3 rounded-xl border border-line px-4 focus-within:border-ink"><UserRound size={16} className="text-muted" /><input required autoComplete="name" value={fullName} onChange={(event) => setFullName(event.target.value)} placeholder="Alex Morgan" className="h-12 w-full bg-transparent text-sm outline-none placeholder:text-[#a1a19c]" /></span>
              </label>
            )}
            <label className="block">
              <span className="mb-2 block text-xs font-medium">Work email</span>
              <span className="flex items-center gap-3 rounded-xl border border-line px-4 focus-within:border-ink"><Mail size={16} className="text-muted" /><input required type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="you@company.com" className="h-12 w-full bg-transparent text-sm outline-none placeholder:text-[#a1a19c]" /></span>
            </label>
            {mode !== "forgot" && (
              <label className="block">
                <span className="mb-2 flex items-center justify-between text-xs font-medium"><span>Password</span>{mode === "login" && <Link href="/forgot-password" className="text-muted transition hover:text-ink">Forgot password?</Link>}</span>
                <span className="flex items-center gap-3 rounded-xl border border-line px-4 focus-within:border-ink"><LockKeyhole size={16} className="text-muted" /><input required minLength={8} type="password" autoComplete={mode === "login" ? "current-password" : "new-password"} value={password} onChange={(event) => setPassword(event.target.value)} placeholder="At least 8 characters" className="h-12 w-full bg-transparent text-sm outline-none placeholder:text-[#a1a19c]" /></span>
              </label>
            )}
            {error && <p role="alert" className="rounded-xl bg-[#fbf4f3] px-4 py-3 text-xs leading-5 text-negative">{error}</p>}
            {message && <p role="status" className="rounded-xl bg-soft px-4 py-3 text-xs leading-5 text-muted">{message}</p>}
            <MagneticButton type="submit" disabled={busy} strength={0} className="flex w-full items-center justify-center gap-2 rounded-full bg-ink px-5 py-4 text-sm font-semibold text-white transition hover:bg-[#30302e] disabled:opacity-60">
              {busy ? "One moment…" : mode === "login" ? "Sign in" : mode === "signup" ? "Create your account" : "Send reset link"}<ArrowUpRight size={15} />
            </MagneticButton>
          </form>
          {!supabase && mode !== "forgot" && (
            <button onClick={signInDemo} className="mt-3 w-full rounded-full border border-line px-5 py-3 text-xs font-semibold transition hover:border-ink hover:bg-soft">Explore the live preview</button>
          )}
          <p className="mt-7 text-center text-xs text-muted">
            {mode === "login" ? <>New to Agency Grid? <Link href="/signup" className="font-semibold text-ink underline underline-offset-4">Create an account</Link></> : mode === "signup" ? <>Already have an account? <Link href="/login" className="font-semibold text-ink underline underline-offset-4">Sign in</Link></> : <>Remembered it? <Link href="/login" className="font-semibold text-ink underline underline-offset-4">Back to sign in</Link></>}
          </p>
        </div>
        <p className="text-xs text-muted">© {new Date().getFullYear()} {brand.name}. Thoughtfully built for commerce.</p>
      </section>
      <aside className="relative hidden min-h-screen flex-col justify-between overflow-hidden bg-[#111] p-12 text-white lg:flex xl:p-16">
        <div className="site-grid-dark absolute inset-0 opacity-70" />
        <div className="relative z-10 flex items-center justify-between"><Logo variant="light" /><span className="eyebrow text-white/45">{brand.tagline}</span></div>
        <div className="relative z-10 max-w-[560px] pb-6">
          <div className="mb-8 grid grid-cols-3 gap-2 opacity-70">{Array.from({ length: 24 }, (_, i) => <span key={i} className={`aspect-square rounded-[3px] border border-white/20 ${[0, 5, 11, 16, 22].includes(i) ? "bg-white/70" : "bg-white/[.04]"}`} />)}</div>
          <h2 className="text-5xl font-medium leading-[.96] tracking-[-.07em] xl:text-6xl">Clarity is a<br />competitive edge.</h2>
          <p className="mt-6 max-w-md text-sm leading-6 text-white/55">A calmer command centre for the decisions that move your store forward.</p>
          <div className="mt-10 flex items-center gap-4 text-xs text-white/50"><span className="h-px w-10 bg-white/35" />{brand.tagline}</div>
        </div>
        <p className="relative z-10 text-xs text-white/35">Private by design. Built for better decisions.</p>
      </aside>
    </main>
  );
}
