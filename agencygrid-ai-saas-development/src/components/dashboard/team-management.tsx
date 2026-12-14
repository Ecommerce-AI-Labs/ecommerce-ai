"use client";

import { useEffect, useState } from "react";
import { ArrowRight, BriefcaseBusiness, CircleHelp, LoaderCircle, UsersRound } from "lucide-react";

type Member = { id: string; fullName: string; email: string; role: string; status: string; joinedAt: string };
type Client = { id: string; name: string; type: string; currencyCode: string | null; linkedAt: string };

export function TeamManagement({ workspaceType }: { workspaceType: "business" | "agency" }) {
  const [members, setMembers] = useState<Member[]>([]);
  const [clients, setClients] = useState<Client[]>([]);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    Promise.all([
      fetch("/api/team").then(async (response) => { const data = await response.json() as { members?: Member[]; error?: string }; if (!response.ok) throw new Error(data.error ?? "Team could not be loaded."); return data.members ?? []; }),
      workspaceType === "agency" ? fetch("/api/agency/clients").then(async (response) => { const data = await response.json() as { clients?: Client[]; error?: string }; if (!response.ok) throw new Error(data.error ?? "Client relationships could not be loaded."); return data.clients ?? []; }) : Promise.resolve([]),
    ]).then(([team, linkedClients]) => { if (active) { setMembers(team); setClients(linkedClients); } }).catch((caught: unknown) => { if (active) setError(caught instanceof Error ? caught.message : "Workspace members could not be loaded."); }).finally(() => { if (active) setBusy(false); });
    return () => { active = false; };
  }, [workspaceType]);

  return <section>
    <div className="dashboard-page-heading"><p className="dashboard-eyebrow">PEOPLE & ACCESS</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">{workspaceType === "agency" ? "Team & clients" : "Team management"}</h1><p className="mt-2 max-w-xl text-sm leading-6 text-slate-400">See who has an active workspace membership. Client and team access is kept separate by workspace.</p></div>
    {error && <div className="dashboard-inline-error mt-5" role="alert">{error}</div>}
    <div className={`mt-7 grid gap-4 ${workspaceType === "agency" ? "xl:grid-cols-2" : ""}`}>
      <section className="dashboard-table-panel"><div className="flex items-center justify-between border-b border-white/[.08] p-5"><div className="flex items-center gap-3"><span className="grid h-9 w-9 place-items-center rounded-lg bg-cyan-300/[.07] text-cyan-200"><UsersRound size={17}/></span><div><p className="dashboard-card-label">ACTIVE MEMBERSHIPS</p><h2 className="font-display mt-1 text-base font-semibold text-white">Workspace team</h2></div></div><span className="text-xs text-slate-500">{members.length} active</span></div>
        {busy && <p className="flex min-h-36 items-center justify-center gap-2 text-xs text-slate-400"><LoaderCircle size={14} className="animate-spin"/>Loading members…</p>}
        {!busy && !error && members.length === 0 && <p className="px-5 py-8 text-center text-xs text-slate-500">No active members are available in this workspace.</p>}
        {!busy && members.length > 0 && <ul className="divide-y divide-white/[.06]">{members.map((member) => <li key={member.id} className="flex items-center gap-3 px-5 py-3.5"><span className="user-avatar">{member.fullName.trim().slice(0,1).toUpperCase()}</span><span className="min-w-0 flex-1"><span className="block truncate text-xs font-medium text-slate-200">{member.fullName}</span><span className="mt-1 block truncate text-[10px] text-slate-500">{member.email}</span></span><span className="rounded-md border border-white/[.08] px-2 py-1 text-[9px] capitalize text-slate-400">{member.role}</span></li>)}</ul>}
        <div className="border-t border-white/[.07] px-5 py-4"><p className="text-[10px] leading-5 text-slate-500">Invitations and role changes require a configured email delivery flow and verified administrator action. They are not simulated in this build.</p></div>
      </section>
      {workspaceType === "agency" && <section className="dashboard-table-panel"><div className="flex items-center justify-between border-b border-white/[.08] p-5"><div className="flex items-center gap-3"><span className="grid h-9 w-9 place-items-center rounded-lg bg-violet-300/[.07] text-violet-200"><BriefcaseBusiness size={17}/></span><div><p className="dashboard-card-label">EXPLICIT RELATIONSHIPS</p><h2 className="font-display mt-1 text-base font-semibold text-white">Client workspaces</h2></div></div><span className="text-xs text-slate-500">{clients.length} linked</span></div>
        {busy && <p className="flex min-h-36 items-center justify-center gap-2 text-xs text-slate-400"><LoaderCircle size={14} className="animate-spin"/>Loading client relationships…</p>}
        {!busy && !error && clients.length === 0 && <div className="flex min-h-40 flex-col items-center justify-center px-5 text-center"><CircleHelp size={20} className="text-slate-500"/><p className="mt-3 text-sm text-slate-300">No client workspaces are linked.</p><p className="mt-2 max-w-sm text-[10px] leading-5 text-slate-500">Client invitations, acceptance, and relationship management require a delivery/consent workflow before access can be granted. No clients are fabricated.</p></div>}
        {!busy && clients.length > 0 && <ul className="divide-y divide-white/[.06]">{clients.map((client) => <li key={client.id} className="flex items-center gap-3 px-5 py-3.5"><span className="workspace-avatar">{client.name.slice(0,1).toUpperCase()}</span><span className="min-w-0 flex-1"><span className="block truncate text-xs font-medium text-slate-200">{client.name}</span><span className="mt-1 block text-[10px] text-slate-500">{client.currencyCode || "Currency not set"}</span></span><span className="rounded-md border border-white/[.08] px-2 py-1 text-[9px] text-slate-400">Linked</span></li>)}</ul>}
        <div className="border-t border-white/[.07] px-5 py-4"><a href="/dashboard/settings" className="text-[10px] text-cyan-200 hover:text-white">Review agency settings <ArrowRight size={12} className="ml-1 inline"/></a></div>
      </section>}
    </div>
  </section>;
}
