"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api/client";
import type { HealthResponse, ModulesResponse } from "@/types/api";

function Status({ ok, label }: { ok: boolean; label: string }) {
  return (
    <div className="flex items-center gap-2">
      <span
        className={`h-2 w-2 rounded-full ${ok ? "bg-emerald-400" : "bg-rose-400"}`}
      />
      {label}: {ok ? "Connected" : "Unavailable"}
    </div>
  );
}

export default function Overview() {
  const [modules, setModules] = useState<ModulesResponse>();
  const [health, setHealth] = useState<HealthResponse>();
  const [error, setError] = useState(false);
  useEffect(() => {
    Promise.all([api.modules(), api.health()])
      .then(([m, h]) => {
        setModules(m);
        setHealth(h);
      })
      .catch(() => setError(true));
  }, []);
  const backendOk = Boolean(health);
  return (
    <div className="p-8">
      <header className="mb-10">
        <p className="mb-2 text-sm text-cyan-400">Engineering workspace</p>
        <h1 className="text-3xl font-semibold">RAG Engineering Lab</h1>
        <p className="mt-3 max-w-2xl text-slate-400">
          A modular monolith for building and comparing twelve independent
          retrieval-augmented generation architectures.
        </p>
      </header>
      <div className="grid gap-4 md:grid-cols-4">
        <Metric label="Planned modules" value={modules?.total_planned ?? "—"} />
        <Metric
          label="Registered modules"
          value={modules?.total_registered ?? "—"}
        />
        <Metric label="Development phase" value="Phase 00" />
        <Metric label="Environment" value={health?.environment ?? "—"} />
      </div>
      <section className="mt-8 rounded-xl border border-slate-800 bg-slate-900/60 p-6">
        <h2 className="mb-4 text-lg font-medium">System status</h2>
        <div className="grid gap-3 text-sm text-slate-300 md:grid-cols-2">
          <Status ok={backendOk} label="Backend API" />
          <Status ok={health?.database === "connected"} label="PostgreSQL" />
        </div>
        {error && (
          <p className="mt-4 text-sm text-amber-300">
            The backend is unavailable. Start FastAPI to load live connectivity
            and module data.
          </p>
        )}
      </section>
      <section className="mt-8">
        <h2 className="mb-4 text-lg font-medium">Registered modules</h2>
        {modules?.modules.map((module) => (
          <Link
            key={module.id}
            href={`/modules/${module.slug}`}
            className="block rounded-xl border border-slate-800 bg-slate-900/60 p-5 hover:border-cyan-500"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-cyan-400">Module {module.id}</p>
                <h3 className="mt-1 text-xl font-medium">{module.name}</h3>
                <p className="mt-2 text-sm text-slate-400">
                  {module.application}
                </p>
              </div>
              <span className="rounded-full bg-slate-800 px-3 py-1 text-xs text-slate-400">
                {module.status}
              </span>
            </div>
          </Link>
        ))}
      </section>
    </div>
  );
}
function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-semibold">{value}</p>
    </div>
  );
}
