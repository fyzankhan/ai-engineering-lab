"use client";

import { useEffect, useMemo, useState } from "react";
import ReactMarkdown from "react-markdown";
import { ApiError } from "@/lib/api/client";
import { LoadingPanel } from "@/components/ui/loading";
import { useGroqGeneration, useGroqModels, useGroqStatus } from "@/modules/integrations/groq/hooks";
import type { GroqGenerateRequest } from "@/modules/integrations/groq/types";

const defaultUserPrompt = "Explain retrieval-augmented generation in three concise sentences.";

export default function GroqPlaygroundPage() {
  const status = useGroqStatus();
  const models = useGroqModels();
  const generation = useGroqGeneration();
  const [model, setModel] = useState("");
  const [systemPrompt, setSystemPrompt] = useState("You are a helpful assistant.");
  const [userPrompt, setUserPrompt] = useState(defaultUserPrompt);
  const [temperature, setTemperature] = useState(0);
  const [maxTokens, setMaxTokens] = useState(512);
  const [lastRequest, setLastRequest] = useState<GroqGenerateRequest | null>(null);
  useEffect(() => { if (models.data && !model) setModel(models.data.default_model); }, [models.data, model]);
  const error = generation.error instanceof ApiError ? generation.error.message : generation.error instanceof Error ? generation.error.message : null;
  const canGenerate = Boolean(status.data?.configured && userPrompt.trim() && !generation.isPending);
  const requestPreview = useMemo(() => lastRequest ? JSON.stringify(lastRequest, null, 2) : "No request sent yet.", [lastRequest]);
  function submit(event: React.FormEvent) { event.preventDefault(); const payload = { model: model || undefined, system_prompt: systemPrompt, user_prompt: userPrompt, temperature, max_tokens: maxTokens }; setLastRequest(payload); generation.mutate(payload); }
  function reset() { setSystemPrompt("You are a helpful assistant."); setUserPrompt(defaultUserPrompt); setTemperature(0); setMaxTokens(512); setLastRequest(null); generation.reset(); }
  if (status.isLoading || models.isLoading) return <LoadingPanel label="Loading Groq configuration..." />;
  return <main className="p-8"><header className="mb-8"><p className="text-sm text-cyan-400">Global Integration</p><h1 className="mt-2 text-3xl font-semibold">Groq LLM Playground</h1><p className="mt-3 text-slate-400">Send a controlled chat completion request through the shared backend integration.</p></header>
    {status.data && <div className={`mb-6 rounded-lg border px-4 py-3 text-sm ${status.data.configured ? "border-emerald-800 bg-emerald-950/30 text-emerald-300" : "border-amber-800 bg-amber-950/30 text-amber-300"}`}>{status.data.message}</div>}
    {status.isError && <div className="mb-6 rounded-lg border border-red-800 bg-red-950/30 px-4 py-3 text-sm text-red-300">Unable to read Groq status. Check that the backend is running.</div>}
    <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_minmax(320px,0.7fr)]"><form onSubmit={submit} className="rounded-xl border border-slate-800 bg-slate-900/60 p-6">
      <div className="grid gap-5 sm:grid-cols-2"><label className="text-sm text-slate-300">Model<select value={model} onChange={(e) => setModel(e.target.value)} className="mt-2 h-10 w-full rounded-md border border-slate-700 bg-slate-950 px-3 text-sm text-slate-100">{(models.data?.models ?? []).map((item) => <option key={item}>{item}</option>)}</select></label><label className="text-sm text-slate-300">Max tokens<input type="number" min={1} max={8192} value={maxTokens} onChange={(e) => setMaxTokens(Number(e.target.value))} className="mt-2 h-10 w-full rounded-md border border-slate-700 bg-slate-950 px-3 text-sm text-slate-100" /></label></div>
      <label className="mt-5 block text-sm text-slate-300">Temperature <span className="text-cyan-400">{temperature.toFixed(1)}</span><input type="range" min={0} max={2} step={0.1} value={temperature} onChange={(e) => setTemperature(Number(e.target.value))} className="mt-3 w-full accent-cyan-500" /></label>
      <label className="mt-5 block text-sm text-slate-300">System prompt<textarea value={systemPrompt} onChange={(e) => setSystemPrompt(e.target.value)} rows={3} className="mt-2 w-full rounded-md border border-slate-700 bg-slate-950 p-3 text-sm text-slate-100" /></label>
      <label className="mt-5 block text-sm text-slate-300">User prompt<textarea required value={userPrompt} onChange={(e) => setUserPrompt(e.target.value)} rows={7} className="mt-2 w-full rounded-md border border-slate-700 bg-slate-950 p-3 text-sm text-slate-100" /></label>
      {error && <p className="mt-4 text-sm text-red-300">{error}</p>}<div className="mt-5 flex gap-3"><button disabled={!canGenerate} className="rounded-md bg-cyan-500 px-4 py-2 text-sm font-medium text-slate-950 disabled:cursor-not-allowed disabled:opacity-50">{generation.isPending ? "Generating..." : "Generate response"}</button><button type="button" onClick={reset} className="rounded-md border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:bg-slate-800">Reset</button></div>
    </form><section className="rounded-xl border border-slate-800 bg-slate-900/60 p-6"><h2 className="text-lg font-medium">Response</h2>{generation.isPending ? <div className="mt-5 animate-pulse space-y-3"><div className="h-4 rounded bg-slate-800" /><div className="h-4 w-4/5 rounded bg-slate-800" /><div className="h-4 w-3/5 rounded bg-slate-800" /></div> : generation.data ? <><div className="prose prose-invert mt-5 max-w-none text-sm"><ReactMarkdown skipHtml>{generation.data.response}</ReactMarkdown></div><div className="mt-6 grid grid-cols-2 gap-2 text-xs text-slate-400"><span>Input: {generation.data.input_tokens ?? "—"}</span><span>Output: {generation.data.output_tokens ?? "—"}</span><span>Total: {generation.data.total_tokens ?? "—"}</span><span>Latency: {generation.data.latency_ms} ms</span></div></> : <p className="mt-5 text-sm text-slate-500">Your generated response will appear here.</p>}</section></div>
    <section className="mt-6 rounded-xl border border-slate-800 bg-slate-900/60 p-6"><h2 className="text-lg font-medium">Request inspector</h2><p className="mt-1 text-sm text-slate-500">Sanitized payload sent to the backend. Credentials are never exposed.</p><pre className="mt-4 overflow-auto rounded-md bg-slate-950 p-4 text-xs text-slate-400">{requestPreview}</pre>{generation.data && <p className="mt-3 text-xs text-slate-500">Request ID: {generation.data.request_id} · Finish reason: {generation.data.finish_reason ?? "—"}</p>}</section></main>;
}
