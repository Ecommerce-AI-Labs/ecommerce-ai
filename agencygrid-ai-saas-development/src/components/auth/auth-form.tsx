"use client";

import Link from "next/link";
import { useState, type FormEvent, type ReactNode } from "react";
import { Eye, EyeOff, LoaderCircle, MoveLeft } from "lucide-react";
import { z } from "zod";
import { createSupabaseBrowserClient } from "@/lib/supabase/client";

export type AuthMode = "signin" | "signup" | "recover" | "update";

const emailSchema = z.string().trim().email("Enter a valid email address.");

const copy: Record<AuthMode, { eyebrow: string; title: string; description: string }> = {
  signin: { eyebrow: "WELCOME BACK", title: "Your operation, in focus.", description: "Sign in to continue to your AgencyGrid workspace." },
  signup: { eyebrow: "START WITH CLARITY", title: "Build your command centre.", description: "Create an account. We’ll guide you through your workspace setup." },
  recover: { eyebrow: "ACCOUNT RECOVERY", title: "Let’s get you back in.", description: "We’ll send a secure password reset link to your email." },
  update: { eyebrow: "SECURE YOUR ACCOUNT", title: "Choose a new password.", description: "Use a unique password that you don’t use elsewhere." },
};

function Field({
  label,
  name,
  type = "text",
  placeholder,
  autoComplete,
  required = true,
  minLength,
  trailing,
}: {
  label: string;
  name: string;
  type?: string;
  placeholder?: string;
  autoComplete?: string;
  required?: boolean;
  minLength?: number;
  trailing?: ReactNode;
}) {
  return (
    <label className="auth-field block">
      <span className="mb-2 block text-[13px] font-medium text-slate-300">{label}</span>
      <span className="relative block">
        <input
          className="auth-input w-full rounded-xl px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-cyan-300/70 focus:ring-2 focus:ring-cyan-300/10"
          name={name}
          type={type}
          placeholder={placeholder}
          autoComplete={autoComplete}
          required={required}
          minLength={minLength}
          aria-label={label}
        />
        {trailing}
      </span>
    </label>
  );
}

export function AuthForm({ mode }: { mode: AuthMode }) {
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ text: string; kind: "error" | "success" | "info" } | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  const supabase = createSupabaseBrowserClient();
  const page = copy[mode];

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setMessage(null);

    const form = new FormData(event.currentTarget);
    const email = String(form.get("email") ?? "").trim().toLowerCase();
    const password = String(form.get("password") ?? "");

    if (!supabase) {
      setMessage({ text: "Authentication is not configured yet. Add the existing Supabase project URL and publishable key to your local environment, then restart the app.", kind: "info" });
      setBusy(false);
      return;
    }

    const emailResult = emailSchema.safeParse(email);
    if (!emailResult.success) {
      setMessage({ text: emailResult.error.issues[0]?.message ?? "Check your email address.", kind: "error" });
      setBusy(false);
      return;
    }

    try {
      if (mode === "signup") {
        const fullName = String(form.get("fullName") ?? "").trim();
        const accountType = String(form.get("accountType") ?? "business");
        const confirmation = String(form.get("confirmPassword") ?? "");
        const acceptedTerms = form.get("terms") === "on";
        if (fullName.length < 2) throw new Error("Enter your full name.");
        if (password.length < 10) throw new Error("Use a password with at least 10 characters.");
        if (password !== confirmation) throw new Error("The passwords do not match.");
        if (!acceptedTerms) throw new Error("Accept the terms to create an account.");
        if (accountType !== "business" && accountType !== "agency") throw new Error("Choose a valid account type.");

        const { data, error } = await supabase.auth.signUp({
          email,
          password,
          options: {
            emailRedirectTo: `${window.location.origin}/auth/callback?next=/onboarding`,
            data: { full_name: fullName, account_type: accountType },
          },
        });
        if (error) throw error;
        if (data.session) {
          window.location.assign("/onboarding");
          return;
        }
        setMessage({ text: "Account request received. Check your inbox and confirm your email before continuing to onboarding.", kind: "success" });
      } else if (mode === "signin") {
        if (password.length < 1) throw new Error("Enter your password.");
        const { error } = await supabase.auth.signInWithPassword({ email, password });
        if (error) throw error;
        window.location.assign("/auth/redirect");
        return;
      } else if (mode === "recover") {
        const { error } = await supabase.auth.resetPasswordForEmail(email, {
          redirectTo: `${window.location.origin}/auth/callback?next=/reset-password`,
        });
        if (error) throw error;
        setMessage({ text: "If an account exists for this address, a secure reset link is on its way.", kind: "success" });
      } else {
        const confirmation = String(form.get("confirmPassword") ?? "");
        if (password.length < 10) throw new Error("Use a password with at least 10 characters.");
        if (password !== confirmation) throw new Error("The passwords do not match.");
        const { error } = await supabase.auth.updateUser({ password });
        if (error) throw error;
        setMessage({ text: "Your password was updated. Taking you to your workspace…", kind: "success" });
        window.setTimeout(() => window.location.assign("/auth/redirect"), 900);
        return;
      }
    } catch (error) {
      setMessage({ text: error instanceof Error ? error.message : "That request could not be completed. Please try again.", kind: "error" });
    } finally {
      setBusy(false);
    }
  }

  const inputType = showPassword ? "text" : "password";
  const passwordTrailing = (
    <button
      type="button"
      className="password-toggle absolute right-3 top-1/2 -translate-y-1/2 rounded-md p-1.5 text-slate-400 hover:text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-cyan-300"
      aria-label={showPassword ? "Hide password" : "Show password"}
      onClick={() => setShowPassword((shown) => !shown)}
    >
      {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
    </button>
  );

  return (
    <section className="auth-panel w-full max-w-[480px] rounded-[24px] p-7 sm:p-10">
      <p className="mb-3 text-[11px] font-semibold tracking-[0.22em] text-cyan-300">{page.eyebrow}</p>
      <h1 className="font-display text-3xl font-semibold tracking-tight text-white sm:text-[36px]">{page.title}</h1>
      <p className="mt-3 text-sm leading-6 text-slate-400">{page.description}</p>

      <form className="mt-8 space-y-5" onSubmit={submit} noValidate>
        {mode === "signup" && (
          <>
            <Field label="Full name" name="fullName" placeholder="Your name" autoComplete="name" />
            <label className="auth-field block">
              <span className="mb-2 block text-[13px] font-medium text-slate-300">I’m creating an account for</span>
              <select className="auth-input w-full rounded-xl px-4 py-3 text-sm text-white outline-none focus:border-cyan-300/70" name="accountType" defaultValue="business">
                <option value="business">My business</option>
                <option value="agency">An agency</option>
              </select>
            </label>
          </>
        )}

        {mode !== "update" && <Field label="Email address" name="email" type="email" placeholder="you@company.com" autoComplete="email" />}

        {mode !== "recover" && (
          <>
            <Field label="Password" name="password" type={inputType} placeholder={mode === "signin" ? "Enter your password" : "At least 10 characters"} autoComplete={mode === "signin" ? "current-password" : "new-password"} minLength={mode === "signin" ? undefined : 10} trailing={passwordTrailing} />
            {(mode === "signup" || mode === "update") && (
              <Field
                label="Confirm password"
                name="confirmPassword"
                type={showConfirm ? "text" : "password"}
                placeholder="Enter your password again"
                autoComplete="new-password"
                minLength={10}
                trailing={(
                  <button
                    type="button"
                    className="password-toggle absolute right-3 top-1/2 -translate-y-1/2 rounded-md p-1.5 text-slate-400 hover:text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-cyan-300"
                    aria-label={showConfirm ? "Hide confirmation password" : "Show confirmation password"}
                    onClick={() => setShowConfirm((shown) => !shown)}
                  >
                    {showConfirm ? <EyeOff size={17} /> : <Eye size={17} />}
                  </button>
                )}
              />
            )}
          </>
        )}

        {mode === "signup" && (
          <label className="flex items-start gap-3 text-xs leading-5 text-slate-400">
            <input name="terms" type="checkbox" className="mt-1 accent-cyan-300" required />
            <span>I agree to the <Link href="/terms" className="text-cyan-300 underline decoration-cyan-300/30 underline-offset-4">terms of service</Link> and <Link href="/privacy" className="text-cyan-300 underline decoration-cyan-300/30 underline-offset-4">privacy notice</Link>.</span>
          </label>
        )}

        {mode === "signin" && (
          <div className="flex items-center justify-between gap-4 text-xs text-slate-400">
            <label className="flex items-center gap-2.5"><input name="remember" type="checkbox" defaultChecked className="accent-cyan-300" />Keep me signed in</label>
            <Link href="/forgot-password" className="text-cyan-300 transition hover:text-white">Forgot password?</Link>
          </div>
        )}

        {message && (
          <div className={`auth-message rounded-xl px-4 py-3 text-sm leading-5 ${message.kind === "error" ? "auth-message-error" : message.kind === "success" ? "auth-message-success" : "auth-message-info"}`} role={message.kind === "error" ? "alert" : "status"}>
            {message.text}
          </div>
        )}

        <button className="auth-submit flex w-full items-center justify-center gap-2 rounded-xl px-5 py-3.5 text-sm font-semibold text-[#071118] transition hover:-translate-y-0.5 hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-60" type="submit" disabled={busy}>
          {busy ? <><LoaderCircle size={16} className="animate-spin" /> Working…</> : <>{mode === "signin" ? "Sign in" : mode === "signup" ? "Create account" : mode === "recover" ? "Send reset link" : "Update password"}</>}
        </button>
      </form>

      {mode === "signin" && <p className="mt-7 text-center text-sm text-slate-400">New to AgencyGrid? <Link className="font-medium text-cyan-300 hover:text-white" href="/signup">Create an account</Link></p>}
      {mode === "signup" && <p className="mt-7 text-center text-sm text-slate-400">Already have an account? <Link className="font-medium text-cyan-300 hover:text-white" href="/signin">Sign in</Link></p>}
      {mode === "recover" && <Link className="mt-7 inline-flex items-center gap-2 text-sm text-slate-400 transition hover:text-white" href="/signin"><MoveLeft size={15} /> Back to sign in</Link>}
      {mode === "update" && <p className="mt-6 text-center text-xs leading-5 text-slate-500">If you did not request this change, close this page and contact your workspace administrator.</p>}
    </section>
  );
}
