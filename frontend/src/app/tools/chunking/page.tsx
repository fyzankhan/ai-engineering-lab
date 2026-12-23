"use client";
import { ChunkInspector } from "@/components/chunking/chunk-inspector";
export default function ChunkingToolPage() {
  return (
    <main className="p-8">
      <header className="mb-8">
        <p className="text-sm text-cyan-600 dark:text-cyan-400">Global Tool</p>
        <h1 className="mt-2 text-3xl font-semibold text-foreground">
          Chunk Inspector
        </h1>
        <p className="mt-3 text-muted-foreground">
          Experiment with recursive character splitting using measured
          boundaries and statistics.
        </p>
      </header>
      <ChunkInspector title="Global Chunk Inspector" />
    </main>
  );
}
