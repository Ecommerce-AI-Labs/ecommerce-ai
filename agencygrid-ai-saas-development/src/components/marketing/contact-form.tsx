"use client";

import { useState, type CSSProperties, type FormEvent } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { ArrowRight, CheckCircle2, LoaderCircle, Sparkles } from "lucide-react";

export function ContactForm() {
  const reduceMotion = useReducedMotion();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sent, setSent] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    const formElement = event.currentTarget;
    const values = Object.fromEntries(new FormData(formElement).entries());
    try {
      const response = await fetch("/api/contact", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(values) });
      const result = await response.json().catch(() => ({})) as { error?: string };
      if (!response.ok) throw new Error(result.error ?? "Your message could not be sent.");
      setSent(true);
      formElement.reset();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Your message could not be sent. Please try again.");
    } finally { setBusy(false); }
  }

  return (
    <div className="contact-form-shell">
      <AnimatePresence mode="wait" initial={false}>
        {sent ? <motion.div key="success" className="contact-success" initial={reduceMotion ? { opacity: 0 } : { opacity: 0, scale: .94, y: 10 }} animate={{ opacity: 1, scale: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ type: "spring", stiffness: 240, damping: 22 }} role="status" aria-live="polite">
          <div className="success-burst" aria-hidden="true">{[0, 1, 2, 3, 4, 5, 6, 7].map((item) => <i key={item} style={{ "--burst-index": item } as CSSProperties} />)}</div>
          <span className="grid h-12 w-12 place-items-center rounded-2xl border border-emerald-300/20 bg-emerald-300/[.08] text-emerald-200"><CheckCircle2 size={24} /></span>
          <h3 className="font-display mt-5 text-xl font-semibold text-white">Message received.</h3>
          <p className="mt-2 max-w-sm text-sm leading-6 text-slate-400">Your inquiry was saved successfully. We’ll follow up using the email address you provided.</p>
          <button type="button" onClick={() => setSent(false)} className="button-secondary mt-5">Send another message</button>
        </motion.div> : <motion.form key="form" onSubmit={submit} initial={reduceMotion ? { opacity: 0 } : { opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} className="contact-form" noValidate>
          <div className="grid gap-4 sm:grid-cols-2"><label className="contact-field"><span>Your name</span><input name="name" required minLength={2} maxLength={120} placeholder="Alex Morgan" autoComplete="name" /></label><label className="contact-field"><span>Work email</span><input name="email" required type="email" maxLength={254} placeholder="alex@company.com" autoComplete="email" /></label></div>
          <label className="contact-field"><span>Business or agency <small>optional</small></span><input name="company" maxLength={140} placeholder="Your organization" autoComplete="organization" /></label>
          <label className="contact-field"><span>How can we help?</span><textarea name="message" required minLength={20} maxLength={3000} rows={4} placeholder="Tell us a little about your operation and what you’re looking for…" /></label>
          <label className="contact-honeypot" aria-hidden="true">Leave this field empty<input name="website" tabIndex={-1} autoComplete="off" /></label>
          {error && <p className="contact-error" role="alert">{error}</p>}
          <div className="flex flex-col justify-between gap-4 pt-1 sm:flex-row sm:items-center"><p className="max-w-xs text-[11px] leading-5 text-slate-500">Your details are used to respond to this inquiry. We don’t claim a reply time we can’t guarantee.</p><button type="submit" disabled={busy} className="button-primary min-w-[175px] justify-center">{busy ? <><LoaderCircle size={15} className="animate-spin" /> Sending…</> : <>Send a message <ArrowRight size={15} /></>}</button></div>
        </motion.form>}
      </AnimatePresence>
    </div>
  );
}
