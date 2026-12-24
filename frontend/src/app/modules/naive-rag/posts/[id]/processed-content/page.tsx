"use client";

import Link from "next/link";
import { useParams } from "next/navigation";

import { ProcessedDocumentView } from "@/components/text-processing/processed-document-view";
import { LoadingPanel } from "@/components/ui/loading";
import { ApiError } from "@/lib/api/client";
import { usePostProcessedContent } from "@/modules/naive-rag/indexing/hooks";

export default function ProcessedContentPage() {
  const params = useParams<{ id: string }>();
  const query = usePostProcessedContent(params.id);
  const error = query.error instanceof ApiError ? query.error.message : "Unable to load processed content.";

  return (
    <main className="p-8">
      <Link href={`/modules/naive-rag/posts/${params.id}/edit`} className="text-sm text-muted-foreground hover:text-foreground">← Back to post</Link>
      <header className="mb-8 mt-6">
        <p className="text-sm text-muted-foreground">Naive RAG · Text Processing</p>
        <h1 className="mt-2 text-3xl font-semibold text-foreground">Processed Content</h1>
        <p className="mt-3 text-muted-foreground">Inspect the original Markdown and canonical normalized content without changing the post or indexing metadata.</p>
      </header>
      {query.isLoading ? <LoadingPanel label="Processing post content" /> : query.error ? <p className="rounded-md border border-rose-600/40 bg-rose-600/10 p-4 text-sm text-rose-600 dark:text-rose-400" role="alert">{error}</p> : query.data ? <ProcessedDocumentView document={query.data} /> : <p className="text-muted-foreground">Processed content was not found.</p>}
    </main>
  );
}
