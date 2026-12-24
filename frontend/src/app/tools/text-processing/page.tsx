"use client";

import { TextProcessingInspector } from "@/components/text-processing/text-processing-inspector";

export default function TextProcessingToolPage() {
  return (
    <main className="p-8">
      <header className="mb-8">
        <p className="text-sm text-muted-foreground">Global Tool</p>
        <h1 className="mt-2 text-3xl font-semibold text-foreground">Text Processing</h1>
        <p className="mt-3 text-muted-foreground">Inspect the canonical Markdown normalization boundary shared by chunking and embeddings.</p>
      </header>
      <TextProcessingInspector />
    </main>
  );
}
