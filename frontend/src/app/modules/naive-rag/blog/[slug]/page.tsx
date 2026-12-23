"use client";

import { useParams } from "next/navigation";
import { ApiError } from "@/lib/api/client";
import { ArticleDetail } from "@/modules/naive-rag/blog/components/article-detail";
import { usePublicPost } from "@/modules/naive-rag/posts/hooks";

export default function PublicPostPage() {
  const params = useParams<{ slug: string }>();
  const post = usePublicPost(params.slug);
  const error = post.error as ApiError | null;

  if (post.isLoading) return <main className="mx-auto max-w-4xl p-8"><div className="animate-pulse space-y-5"><div className="h-5 w-40 rounded bg-slate-800" /><div className="h-20 w-3/4 rounded bg-slate-800" /><div className="h-4 w-1/2 rounded bg-slate-800" /></div></main>;
  if (error) return <main className="mx-auto max-w-4xl p-8"><div className="rounded-xl border border-rose-800 bg-rose-950/40 p-5 text-rose-200">{error.message}</div></main>;
  if (!post.data) return <main className="mx-auto max-w-4xl p-8 text-slate-400">Post not found.</main>;
  return <ArticleDetail post={post.data} />;
}