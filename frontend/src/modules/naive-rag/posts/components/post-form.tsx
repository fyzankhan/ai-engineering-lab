"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import ReactMarkdown from "react-markdown";
import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { postSchema, type PostFormValues } from "@/modules/naive-rag/posts/schemas";
import type { Category } from "@/modules/naive-rag/categories/types";

export function PostForm({ initialValues, categories, onSubmit, submitting, onCancel }: { initialValues?: PostFormValues; categories: Category[]; onSubmit: (values: PostFormValues) => void; submitting: boolean; onCancel: () => void }) {
  const { register, handleSubmit, watch, reset, formState: { errors } } = useForm<PostFormValues>({ resolver: zodResolver(postSchema), defaultValues: initialValues ?? { category_id: "", title: "", excerpt: "", content: "" } });
  useEffect(() => { reset(initialValues ?? { category_id: "", title: "", excerpt: "", content: "" }); }, [initialValues, reset]);
  const content = watch("content") ?? "";
  return <form onSubmit={handleSubmit(onSubmit)} className="space-y-6"><div className="grid gap-6 lg:grid-cols-2"><div><label htmlFor="post-title" className="mb-1 block text-sm text-slate-300">Title</label><Input id="post-title" {...register("title")} autoFocus />{errors.title && <p className="mt-1 text-xs text-rose-300">{errors.title.message}</p>}</div><div><label htmlFor="post-category" className="mb-1 block text-sm text-slate-300">Category</label><Select id="post-category" {...register("category_id")}><option value="">Select a category</option>{categories.map((category) => <option key={category.id} value={category.id}>{category.name}</option>)}</Select>{errors.category_id && <p className="mt-1 text-xs text-rose-300">{errors.category_id.message}</p>}</div></div><div><label htmlFor="post-excerpt" className="mb-1 block text-sm text-slate-300">Excerpt <span className="text-slate-500">(optional)</span></label><Textarea id="post-excerpt" {...register("excerpt")} className="min-h-20" /></div><div><div className="mb-1 flex items-center justify-between"><label htmlFor="post-content" className="text-sm text-slate-300">Markdown content</label><span className="text-xs text-slate-500">{content.length} characters</span></div><div className="grid gap-4 xl:grid-cols-2"><Textarea id="post-content" {...register("content")} className="min-h-80 font-mono text-xs" placeholder="# Start writing in Markdown…" /><div className="min-h-80 rounded-md border border-slate-700 bg-slate-950 p-4"><p className="mb-3 text-xs uppercase tracking-wider text-slate-500">Preview</p>{content.trim() ? <article className="prose prose-invert prose-sm max-w-none"><ReactMarkdown skipHtml>{content}</ReactMarkdown></article> : <p className="text-sm text-slate-500">Preview will appear here.</p>}</div></div>{errors.content && <p className="mt-1 text-xs text-rose-300">{errors.content.message}</p>}</div><div className="flex justify-end gap-3"><Button type="button" variant="outline" onClick={onCancel}>Cancel</Button><Button type="submit" disabled={submitting}>{submitting ? "Saving…" : "Save draft"}</Button></div></form>;
}

