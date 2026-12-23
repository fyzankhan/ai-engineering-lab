"use client";

import Link from "next/link";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { ApiError } from "@/lib/api/client";
import { useCategories } from "@/modules/naive-rag/categories/hooks";
import { PostForm } from "@/modules/naive-rag/posts/components/post-form";
import { PublicationControls } from "@/modules/naive-rag/posts/components/publication-controls";
import { usePost, usePostMutations } from "@/modules/naive-rag/posts/hooks";
import type { PostFormValues } from "@/modules/naive-rag/posts/schemas";
import { VectorIndexingCard } from "@/modules/naive-rag/indexing/components/vector-indexing-card";

export default function EditPostPage() { const params = useParams<{ id: string }>(); const id = params.id; const router = useRouter(); const post = usePost(id); const categories = useCategories(1, 100, ""); const mutations = usePostMutations(); const error = (post.error ?? mutations.update.error) as ApiError | null; const [notice, setNotice] = useState<string>(); const save = (values: PostFormValues) => mutations.update.mutate({ id, data: values }, { onSuccess: () => router.push("/modules/naive-rag/posts") }); return <div className="p-8"><Link href="/modules/naive-rag/posts" className="text-sm text-cyan-400">ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Ãƒâ€šÃ‚Â Posts</Link><h1 className="mt-4 text-3xl font-semibold">Edit post</h1><p className="mt-2 mb-8 text-slate-400">Update the draft content and metadata.</p>{notice && <p className="mb-4 rounded-md border border-emerald-800 bg-emerald-950/40 p-3 text-sm text-emerald-200">{notice}</p>}{(post.isLoading || categories.isLoading) ? <p className="text-slate-400">Loading postÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬Ãƒâ€šÃ‚Â¦</p> : error ? <div className="rounded-md border border-rose-800 bg-rose-950/40 p-4 text-rose-200">{error.message}</div> : post.data ? <div className="space-y-6"><PublicationControls post={post.data} onChanged={setNotice} /><PostForm initialValues={{ category_id: post.data.category_id, title: post.data.title, excerpt: post.data.excerpt ?? "", content: post.data.content }} categories={categories.data?.items ?? []} onSubmit={save} submitting={mutations.update.isPending} onCancel={() => router.push("/modules/naive-rag/posts")} /><VectorIndexingCard postId={post.data.id} /></div> : <p className="text-slate-400">Post not found.</p>}</div>; }

