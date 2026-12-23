"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { ApiError } from "@/lib/api/client";
import { useCategories } from "@/modules/naive-rag/categories/hooks";
import { PostForm } from "@/modules/naive-rag/posts/components/post-form";
import { usePostMutations } from "@/modules/naive-rag/posts/hooks";
import type { PostFormValues } from "@/modules/naive-rag/posts/schemas";

export default function CreatePostPage() { const router = useRouter(); const categories = useCategories(1, 100, ""); const mutations = usePostMutations(); const error = mutations.create.error as ApiError | null; const save = (values: PostFormValues) => mutations.create.mutate(values, { onSuccess: (post) => router.push(`/modules/naive-rag/posts/${post.id}/edit`), onError: () => undefined }); return <div className="p-8"><Link href="/modules/naive-rag/posts" className="text-sm text-cyan-400">← Posts</Link><h1 className="mt-4 text-3xl font-semibold">Create post</h1><p className="mt-2 mb-8 text-slate-400">New posts are saved as drafts until publishing is implemented.</p>{error && <div className="mb-5 rounded-md border border-rose-800 bg-rose-950/40 p-3 text-sm text-rose-200">{error.message}</div>}{categories.isLoading ? <p className="text-slate-400">Loading categories…</p> : categories.error ? <p className="text-rose-300">Unable to load categories. Create a category first or retry.</p> : categories.data?.items.length === 0 ? <p className="text-slate-400">Create a category before creating a post.</p> : <PostForm categories={categories.data?.items ?? []} onSubmit={save} submitting={mutations.create.isPending} onCancel={() => router.push("/modules/naive-rag/posts")} />}</div>; }

