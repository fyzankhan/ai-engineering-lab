import Link from "next/link";

const planned = ["PostgreSQL", "Groq", "Embeddings", "Qdrant", "Evaluation"];
const itemClass = "block rounded px-3 py-2 text-slate-300 hover:bg-slate-800";

export function SidebarTwoLevel() {
  return <aside className="min-h-screen w-64 shrink-0 border-r border-slate-800 bg-slate-950 p-5"><div className="mb-8 text-lg font-semibold">RAG Lab</div><nav className="space-y-6 text-sm"><section><p className="mb-2 text-xs uppercase tracking-wider text-slate-500">Workspace</p><Link className={itemClass} href="/">Overview</Link></section><section><p className="mb-2 text-xs uppercase tracking-wider text-slate-500">RAG Modules</p><div><Link className="font-medium text-slate-100 block rounded px-3 py-2 hover:bg-slate-800" href="/modules/naive-rag">Module 01 — Naive RAG</Link><div className="ml-3 mt-1 space-y-1 border-l border-slate-800 pl-3"><p className="px-3 py-1 text-[11px] uppercase tracking-wider text-slate-500">Blog Management</p><Link className={itemClass} href="/modules/naive-rag">Overview</Link><Link className={itemClass} href="/modules/naive-rag/categories">Categories</Link><Link className={itemClass} href="/modules/naive-rag/posts">Posts</Link><Link className={itemClass} href="/modules/naive-rag/blog">Published Blog</Link></div></div></section><section><p className="mb-2 text-xs uppercase tracking-wider text-slate-500">Global Integrations</p>{planned.map((item) => <span key={item} className="flex items-center justify-between px-3 py-2 text-slate-500"><span>{item}</span><span className="text-[10px]">PLANNED</span></span>)}</section></nav></aside>;
}

