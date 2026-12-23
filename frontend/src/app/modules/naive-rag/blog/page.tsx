"use client";

import Link from "next/link";
import { useState } from "react";
import { ApiError } from "@/lib/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { usePublicCategories, usePublicPosts } from "@/modules/naive-rag/posts/hooks";

const date = (value: string) => new Date(value).toLocaleDateString();
const PAGE_SIZE = 9;

export default function BlogPage() {
  const [page, setPage] = useState(1); const [search, setSearch] = useState(""); const [term, setTerm] = useState(""); const [categoryId, setCategoryId] = useState(""); const posts = usePublicPosts(page, PAGE_SIZE, term, categoryId); const categories = usePublicCategories(); const error = posts.error as ApiError | null; const totalPages = posts.data ? Math.max(1, Math.ceil(posts.data.total / PAGE_SIZE)) : 1;
  const submitSearch = () => { setPage(1); setTerm(search); };
  return <div className="mx-auto max-w-6xl p-8"><div className="mb-10"><Link href="/modules/naive-rag" className="text-sm text-cyan-400">← Module 01</Link><h1 className="mt-4 text-4xl font-semibold">Published Blog</h1><p className="mt-3 text-slate-400">Insights from the AI-Powered Blog Platform.</p></div><div className="mb-8 grid gap-3 md:grid-cols-[1fr_220px_auto]"><Input value={search} onChange={(event) => setSearch(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter") submitSearch(); }} placeholder="Search published titles…" aria-label="Search published posts" /><Select value={categoryId} onChange={(event) => { setPage(1); setCategoryId(event.target.value); }} aria-label="Filter published posts by category"><option value="">All categories</option>{categories.data?.items.map((category) => <option key={category.id} value={category.id}>{category.name}</option>)}</Select><Button variant="outline" onClick={submitSearch}>Search</Button></div>{posts.isLoading ? <p className="text-slate-400">Loading published posts…</p> : error ? <div className="rounded-md border border-rose-800 bg-rose-950/40 p-4 text-rose-200">{error.message}</div> : posts.data?.items.length === 0 ? <p className="rounded-xl border border-slate-800 p-8 text-slate-400">No published posts found.</p> : <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">{posts.data?.items.map((post) => <article key={post.id} className="flex flex-col rounded-xl border border-slate-800 bg-slate-900/60 p-6"><p className="text-xs uppercase tracking-wider text-cyan-400">{post.category.name}</p><h2 className="mt-3 text-xl font-semibold text-slate-100">{post.title}</h2><p className="mt-2 text-xs text-slate-500">{post.published_at && date(post.published_at)}</p><p className="mt-4 flex-1 text-sm leading-6 text-slate-400">{post.excerpt || `${post.content.slice(0, 140)}${post.content.length > 140 ? "…" : ""}`}</p><Link href={`/modules/naive-rag/blog/${post.slug}`} className="mt-5 text-sm font-medium text-cyan-400 hover:text-cyan-300">Read post →</Link></article>)}</div>}<div className="mt-8 flex items-center justify-end gap-3 text-sm text-slate-400"><span>Page {page} of {totalPages}</span><Button variant="outline" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</Button><Button variant="outline" disabled={page >= totalPages} onClick={() => setPage(page + 1)}>Next</Button></div></div>;
}

