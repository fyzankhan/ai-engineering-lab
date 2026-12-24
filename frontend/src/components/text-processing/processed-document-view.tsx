"use client";

import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { ProcessedDocument } from "@/modules/integrations/text-processing/types";

export function ProcessedDocumentView({ document }: { document: ProcessedDocument }) {
  const [copied, setCopied] = useState(false);
  const statistics = document.statistics;

  async function copyOutput() {
    await navigator.clipboard?.writeText(document.normalized_content);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1500);
  }

  const values = [
    ["Original characters", statistics.original_character_count],
    ["Normalized characters", statistics.normalized_character_count],
    ["Original words", statistics.original_word_count],
    ["Normalized words", statistics.normalized_word_count],
    ["Paragraphs", statistics.paragraph_count],
    ["Headings", statistics.heading_count],
    ["Character reduction", `${statistics.character_reduction_percentage}%`],
    ["Processing latency", `${document.processing_duration_ms} ms`],
  ] as const;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-2">
        <Badge>{document.processing_version}</Badge>
        <Badge>{document.source_type}</Badge>
        {document.title && <span className="text-sm text-muted-foreground">{document.title}</span>}
      </div>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {values.map(([label, value]) => (
          <Card key={label}>
            <CardContent className="p-4">
              <p className="text-xs text-muted-foreground">{label}</p>
              <p className="mt-1 text-lg font-semibold text-foreground">{value}</p>
            </CardContent>
          </Card>
        ))}
      </div>
      <div className="grid gap-6 xl:grid-cols-2">
        <Card>
          <CardHeader><CardTitle>Original Markdown</CardTitle></CardHeader>
          <CardContent><pre className="max-h-[32rem] overflow-auto whitespace-pre-wrap rounded-md bg-muted p-4 text-sm leading-6 text-foreground">{document.raw_content}</pre></CardContent>
        </Card>
        <Card>
          <CardHeader className="flex-row items-center justify-between space-y-0">
            <CardTitle>Normalized plain text</CardTitle>
            <Button type="button" variant="outline" onClick={copyOutput}>{copied ? "Copied" : "Copy"}</Button>
          </CardHeader>
          <CardContent><pre className="max-h-[32rem] overflow-auto whitespace-pre-wrap rounded-md bg-muted p-4 text-sm leading-6 text-foreground">{document.normalized_content}</pre></CardContent>
        </Card>
      </div>
      <Card>
        <CardHeader><CardTitle>Document metadata</CardTitle></CardHeader>
        <CardContent>
          <div className="mb-4 grid gap-2 text-sm text-muted-foreground sm:grid-cols-3">
            <span>Document ID: <strong className="font-medium text-foreground">{document.document_id}</strong></span>
            <span>Source ID: <strong className="font-medium text-foreground">{document.source_id ?? "—"}</strong></span>
            <span>Duration: <strong className="font-medium text-foreground">{document.processing_duration_ms} ms</strong></span>
          </div>
          <pre className="max-h-72 overflow-auto rounded-md bg-muted p-4 text-xs text-muted-foreground">{JSON.stringify(document.metadata, null, 2)}</pre>
        </CardContent>
      </Card>
    </div>
  );
}
