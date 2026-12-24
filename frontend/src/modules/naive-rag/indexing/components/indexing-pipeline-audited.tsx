export function IndexingPipelineAudited() {
  const stages = [
    ["PostgreSQL Post", "implemented", "border-emerald-500/20 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"],
    ["Text Normalization", "implemented", "border-emerald-500/20 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"],
    ["Recursive Chunking", "implemented", "border-emerald-500/20 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"],
    ["Local Embeddings", "real model unverified", "border-amber-500/20 bg-amber-500/10 text-amber-700 dark:text-amber-300"],
    ["Qdrant Vector Storage", "pending", "border-border bg-muted text-muted-foreground"],
  ] as const;

  return <div className="flex flex-wrap items-center gap-2 text-xs">{stages.map(([name, status], index) => <span key={name} className="contents"><span className={`rounded-md border px-3 py-2 ${stages[index][2]}`}>{name} · {status}</span>{index < stages.length - 1 && <span aria-hidden="true" className="text-muted-foreground">→</span>}</span>)}</div>;
}
