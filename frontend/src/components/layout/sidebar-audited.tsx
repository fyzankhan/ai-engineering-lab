import Link from "next/link";
import { BrainCircuit, LayoutDashboard, Layers3, Network } from "lucide-react";

import { ThemeToggle } from "@/components/theme-toggle";

const primaryClass = "flex items-center justify-center rounded-lg p-3 text-muted-foreground hover:bg-muted hover:text-foreground";
const secondaryClass = "block rounded px-3 py-2 text-sm text-muted-foreground hover:bg-muted hover:text-foreground";

export function SidebarAudited() {
  return (
    <aside className="fixed inset-y-0 left-0 z-40 flex h-screen w-[330px] shrink-0 overflow-y-auto border-r border-border bg-background">
      <div className="flex min-h-full w-[82px] flex-col border-r border-border p-3">
        <div className="mb-8 flex justify-center text-primary" title="RAG Engineering Lab" aria-label="RAG Engineering Lab"><BrainCircuit size={26} strokeWidth={1.7} /></div>
        <nav className="space-y-2">
          <Link className={primaryClass} href="/" title="Workspace" aria-label="Workspace"><LayoutDashboard size={20} /></Link>
          <Link className={primaryClass} href="/modules/naive-rag" title="Module 01 - Naive RAG" aria-label="Module 01 - Naive RAG"><Layers3 size={20} /></Link>
          <Link className={primaryClass} href="/integrations/groq" title="Global Integrations - Groq" aria-label="Global Integrations"><Network size={20} /></Link>
        </nav>
        <div className="mt-auto"><ThemeToggle /></div>
      </div>
      <div className="w-[248px] shrink-0 bg-background p-5">
        <p className="mb-2 text-xs uppercase tracking-wider text-muted-foreground">Module 01</p>
        <h2 className="mb-6 text-base font-semibold text-foreground">Naive RAG</h2>
        <section>
          <p className="mb-2 text-xs uppercase tracking-wider text-muted-foreground">Blog Management</p>
          <nav className="space-y-1">
            <Link className={secondaryClass} href="/modules/naive-rag">Overview</Link>
            <Link className={secondaryClass} href="/modules/naive-rag/categories">Categories</Link>
            <Link className={secondaryClass} href="/modules/naive-rag/posts">Posts</Link>
            <Link className={secondaryClass} href="/modules/naive-rag/blog">Published Blog</Link>
          </nav>
        </section>
        <section className="mt-8">
          <p className="mb-2 text-xs uppercase tracking-wider text-muted-foreground">Global Tools</p>
          <nav className="space-y-1">
            <Link className={secondaryClass} href="/integrations/groq">Groq Playground</Link>
            <Link className={secondaryClass} href="/integrations/embeddings">Embeddings</Link>
            <Link className={secondaryClass} href="/tools/text-processing">Text Processing</Link>
            <Link className={secondaryClass} href="/tools/chunking">Chunk Inspector</Link>
          </nav>
        </section>
      </div>
    </aside>
  );
}
