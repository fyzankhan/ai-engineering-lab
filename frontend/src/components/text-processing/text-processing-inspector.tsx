"use client";

import { useState } from "react";

import { ProcessedDocumentView } from "@/components/text-processing/processed-document-view";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { ApiError } from "@/lib/api/client";
import { useNormalizeText } from "@/modules/integrations/text-processing/hooks";
import type { ProcessedDocument } from "@/modules/integrations/text-processing/types";

const sample = "---\ntitle: \"The Matrix\"\nstatus: published\n---\n\n# The Matrix (1999)\n\n**Overview:** A readable article with [OscarBase](https://api.oscarbase.com/).\n\n<script>alert(\"removed\")</script>\n\n- Sound\n- Visual Effects";

export function TextProcessingInspector({ title = "Text Processing Inspector" }: { title?: string }) {
  const [text, setText] = useState(sample);
  const [result, setResult] = useState<ProcessedDocument>();
  const mutation = useNormalizeText();
  const error = mutation.error instanceof ApiError ? mutation.error.message : mutation.error ? "Unable to process this Markdown." : null;

  function submit(event: React.FormEvent) {
    event.preventDefault();
    mutation.mutate({ raw_content: text, source_type: "markdown" }, { onSuccess: setResult });
  }

  function reset() {
    setText("");
    setResult(undefined);
    mutation.reset();
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader><CardTitle>{title}</CardTitle><p className="text-sm text-muted-foreground">Convert Markdown into canonical readable text without changing its semantic content.</p></CardHeader>
        <CardContent>
          <form onSubmit={submit} className="space-y-4">
            <label className="block text-sm font-medium text-foreground" htmlFor="text-processing-input">Raw Markdown</label>
            <Textarea id="text-processing-input" value={text} onChange={(event) => setText(event.target.value)} rows={16} required aria-describedby="text-processing-help" />
            <p id="text-processing-help" className="text-xs text-muted-foreground">Frontmatter, Markdown syntax, HTML tags, scripts, styles, and unwanted control characters are removed from the normalized output.</p>
            <div className="flex flex-wrap gap-3">
              <Button type="submit" disabled={mutation.isPending || !text.trim()}>{mutation.isPending ? "Processing…" : "Process Markdown"}</Button>
              <Button type="button" variant="outline" onClick={reset}>Reset</Button>
            </div>
            {error && <p className="text-sm text-rose-600 dark:text-rose-400" role="alert">{error}</p>}
            {mutation.isPending && <p className="text-sm text-muted-foreground" role="status">Normalizing document…</p>}
          </form>
        </CardContent>
      </Card>
      {result && <ProcessedDocumentView document={result} />}
    </div>
  );
}
