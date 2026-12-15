"use client";

import { useCallback, useEffect, useState } from "react";
import { Activity, Check, ChevronDown, Cpu, Eye, EyeOff, LoaderCircle, PlugZap, RefreshCw, Save, ShieldCheck, Wifi, WifiOff } from "lucide-react";

type Provider = "ollama" | "openai_compatible" | "anthropic";
type Model = { id: string; name: string };
type Config = { provider: Provider; base_url: string; model: string; has_api_key: boolean };
const providerInfo: Record<Provider, { label: string; hint: string; url: string }> = {
  ollama: { label: "Ollama (local models)", hint: "Use models installed on your machine, including Qwen.", url: "http://127.0.0.1:11434" },
  openai_compatible: { label: "OpenAI-compatible API", hint: "OpenAI, compatible hosted APIs, and self-hosted inference servers.", url: "https://api.openai.com/v1" },
  anthropic: { label: "Anthropic", hint: "Connect Claude models using an Anthropic API key.", url: "https://api.anthropic.com" },
};

export function AIModelSettings() {
  const [config, setConfig] = useState<Config>({ provider: "ollama", base_url: providerInfo.ollama.url, model: "", has_api_key: false });
  const [models, setModels] = useState<Model[]>([]);
  const [apiKey, setApiKey] = useState("");
  const [showKey, setShowKey] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<{ kind: "success" | "error" | "info"; text: string } | null>(null);
  const [connected, setConnected] = useState<boolean | null>(null);

  const call = useCallback(async (path: string, init?: RequestInit) => {
    const response = await fetch(`/api/ai/providers${path}`, { ...init, headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) }, cache: "no-store" });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || data.error || `Request failed (${response.status})`);
    return data;
  }, []);

  const loadConfig = useCallback(async () => {
    setLoading(true);
    try {
      const data = await call("");
      setConfig({ provider: data.provider, base_url: data.base_url, model: data.model ?? "", has_api_key: Boolean(data.has_api_key) });
    } catch (error) { setNotice({ kind: "error", text: error instanceof Error ? error.message : "Could not load AI settings." }); }
    finally { setLoading(false); }
  }, [call]);

  const discoverModels = useCallback(async () => {
    setBusy(true); setNotice(null);
    try {
      const data = await call("/models");
      const found = (data.models ?? []) as Model[];
      setModels(found);
      setConnected(true);
      setNotice({ kind: "success", text: found.length ? `Connection successful. ${found.length} model${found.length === 1 ? "" : "s"} found.` : "Connected, but no models were returned. Pull a model in your provider first." });
      if (!config.model && found.length) setConfig(current => ({ ...current, model: found[0].id }));
    } catch (error) { setConnected(false); setNotice({ kind: "error", text: error instanceof Error ? error.message : "Could not discover models." }); }
    finally { setBusy(false); }
  }, [call, config.model]);

  useEffect(() => { void loadConfig(); }, [loadConfig]);

  const changeProvider = (provider: Provider) => {
    setConfig(current => ({ ...current, provider, base_url: providerInfo[provider].url, model: "" }));
    setModels([]); setConnected(null); setNotice(null);
  };

  const save = async () => {
    if (!config.model.trim()) { setNotice({ kind: "error", text: "Choose or enter a model identifier before saving." }); return; }
    setBusy(true); setNotice(null);
    try {
      const payload: Record<string, unknown> = { provider: config.provider, base_url: config.base_url, model: config.model.trim() };
      if (apiKey) payload.api_key = apiKey;
      await call("", { method: "PUT", body: JSON.stringify(payload) });
      setApiKey(""); setConfig(current => ({ ...current, has_api_key: current.has_api_key || Boolean(apiKey) }));
      setNotice({ kind: "success", text: "Saved. This is now your active AI model for new requests." });
    } catch (error) { setNotice({ kind: "error", text: error instanceof Error ? error.message : "Could not save provider settings." }); }
    finally { setBusy(false); }
  };

  const test = async () => {
    setBusy(true); setNotice(null);
    try { const result = await call("/test", { method: "POST", body: "{}" }); setConnected(Boolean(result.connected)); setModels(result.models ?? []); setNotice({ kind: "success", text: `Connection verified. ${result.model_count ?? 0} model(s) available.` }); }
    catch (error) { setConnected(false); setNotice({ kind: "error", text: error instanceof Error ? error.message : "Connection test failed." }); }
    finally { setBusy(false); }
  };

  return <div className="space-y-6">
    <header><p className="text-[10px] font-semibold uppercase tracking-[.16em] text-muted">AI / Configuration</p><h1 className="mt-3 text-3xl font-semibold tracking-[-.06em] sm:text-[38px]">AI model settings</h1><p className="mt-2 max-w-2xl text-xs leading-5 text-muted">Choose the model that powers AgencyGrid. Change providers whenever you need to; your saved conversations remain separate from the model you use.</p></header>
    <section className="rounded-2xl border border-line bg-white p-5 sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-3"><div className="flex items-center gap-3"><span className="grid h-10 w-10 place-items-center rounded-xl bg-soft"><Cpu size={17}/></span><div><h2 className="text-xs font-semibold">Active model provider</h2><p className="mt-1 text-[9px] text-muted">{loading ? "Loading saved configuration…" : "Select the AI service for your workspace."}</p></div></div><span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1.5 text-[9px] font-semibold ${connected === true ? "bg-[#edf6ef] text-[#287342]" : connected === false ? "bg-[#fff0ef] text-[#b43b32]" : "bg-soft text-muted"}`}>{connected === true ? <Wifi size={11}/> : connected === false ? <WifiOff size={11}/> : <Activity size={11}/>} {connected === true ? "Connected" : connected === false ? "Not connected" : "Not tested"}</span></div>
      <div className="mt-6 grid gap-4 md:grid-cols-2"><label className="block text-[9px] font-semibold">Provider<select value={config.provider} onChange={event => changeProvider(event.target.value as Provider)} className="mt-2 h-11 w-full rounded-xl border border-line bg-white px-3 text-[11px] font-medium outline-none focus:border-ink">{Object.entries(providerInfo).map(([key, item]) => <option key={key} value={key}>{item.label}</option>)}</select><span className="mt-2 block font-normal leading-4 text-muted">{providerInfo[config.provider].hint}</span></label><label className="block text-[9px] font-semibold">Base URL / endpoint<input value={config.base_url} onChange={event => setConfig(current => ({ ...current, base_url: event.target.value }))} placeholder={providerInfo[config.provider].url} className="mt-2 h-11 w-full rounded-xl border border-line px-3 text-[11px] font-normal outline-none focus:border-ink"/><span className="mt-2 block font-normal leading-4 text-muted">Use an endpoint reachable from the AgencyGrid backend.</span></label></div>
      <div className="mt-4 grid gap-4 md:grid-cols-2"><div><label className="block text-[9px] font-semibold">Model identifier</label><div className="mt-2 flex gap-2"><select value={models.some(model => model.id === config.model) ? config.model : "__custom"} onChange={event => event.target.value !== "__custom" && setConfig(current => ({ ...current, model: event.target.value }))} className="h-11 min-w-0 flex-1 rounded-xl border border-line bg-white px-3 text-[10px] outline-none focus:border-ink"><option value="__custom">Enter model manually…</option>{models.map(model => <option key={model.id} value={model.id}>{model.name}</option>)}</select><button type="button" onClick={() => void discoverModels()} disabled={busy} className="inline-flex h-11 shrink-0 items-center gap-2 rounded-xl border border-line px-3 text-[9px] font-semibold transition hover:border-ink disabled:opacity-50"><RefreshCw size={12} className={busy ? "animate-spin" : ""}/>Discover</button></div><input value={config.model} onChange={event => setConfig(current => ({ ...current, model: event.target.value }))} placeholder="e.g. qwen3.1:7b" className="mt-2 h-11 w-full rounded-xl border border-line px-3 text-[11px] outline-none focus:border-ink"/><p className="mt-2 text-[9px] leading-4 text-muted">For Ollama, discovery uses the exact tags installed on your Ollama server.</p></div><div><label className="block text-[9px] font-semibold">API key {config.provider === "ollama" ? "(not required)" : config.has_api_key ? "(saved; leave blank to keep)" : "(required)"}</label><div className="relative mt-2"><input type={showKey ? "text" : "password"} value={apiKey} onChange={event => setApiKey(event.target.value)} placeholder={config.has_api_key ? "Stored securely" : config.provider === "ollama" ? "Not required for local Ollama" : "Paste provider API key"} autoComplete="new-password" className="h-11 w-full rounded-xl border border-line px-3 pr-10 text-[11px] outline-none focus:border-ink"/><button type="button" onClick={() => setShowKey(value => !value)} aria-label={showKey ? "Hide API key" : "Show API key"} className="absolute right-3 top-3 text-muted">{showKey ? <EyeOff size={14}/> : <Eye size={14}/>}</button></div><p className="mt-2 text-[9px] leading-4 text-muted">Keys are sent only to your backend and encrypted before storage. Never put keys in the endpoint URL.</p></div></div>
      {notice && <div role="status" className={`mt-5 rounded-xl px-3.5 py-3 text-[10px] leading-5 ${notice.kind === "error" ? "bg-[#fff1ef] text-[#a53c32]" : notice.kind === "success" ? "bg-[#eff7f0] text-[#286d3c]" : "bg-soft text-ink"}`}>{notice.text}</div>}
      <div className="mt-6 flex flex-wrap gap-2 border-t border-line pt-5"><button type="button" onClick={() => void test()} disabled={busy || loading} className="inline-flex h-10 items-center gap-2 rounded-full border border-line px-4 text-[10px] font-semibold transition hover:border-ink disabled:opacity-50">{busy ? <LoaderCircle size={13} className="animate-spin"/> : <PlugZap size={13}/>} Test saved connection</button><button type="button" onClick={() => void save()} disabled={busy || loading} className="inline-flex h-10 items-center gap-2 rounded-full bg-ink px-4 text-[10px] font-semibold text-white transition hover:bg-[#333] disabled:opacity-50"><Save size={13}/> Save & activate</button></div>
    </section>
    <section className="grid gap-3 md:grid-cols-2"><article className="rounded-2xl border border-line bg-white p-5"><span className="grid h-9 w-9 place-items-center rounded-xl bg-soft"><ShieldCheck size={15}/></span><h3 className="mt-4 text-xs font-semibold">Your provider credentials</h3><p className="mt-2 text-[10px] leading-5 text-muted">API keys are stored encrypted on the backend. Each signed-in user has their own provider configuration; changing your model does not overwrite chat history.</p></article><article className="rounded-2xl border border-line bg-white p-5"><span className="grid h-9 w-9 place-items-center rounded-xl bg-soft"><Wifi size={15}/></span><h3 className="mt-4 text-xs font-semibold">Local Ollama connectivity</h3><p className="mt-2 text-[10px] leading-5 text-muted">If the backend is hosted in the cloud, 127.0.0.1 refers to the cloud server—not your PC. Use a secure, authenticated tunnel or host the backend on the same machine as Ollama.</p></article></section>
  </div>;
}
