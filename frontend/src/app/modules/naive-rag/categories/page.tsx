"use client";

import Link from "next/link";
import { useState } from "react";
import { Plus, Pencil, Trash2 } from "lucide-react";
import { ApiError } from "@/lib/api/client";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { LoadingPanel } from "@/components/ui/loading";
import { CategoryForm } from "@/modules/naive-rag/categories/components/category-form";
import { useCategories, useCategoryMutations } from "@/modules/naive-rag/categories/hooks";
import type { Category } from "@/modules/naive-rag/categories/types";
import type { CategoryFormValues } from "@/modules/naive-rag/categories/schemas";

const PAGE_SIZE = 10;
const date = (value: string) => new Date(value).toLocaleDateString();

export default function CategoriesPage() {
  const [page, setPage] = useState(1); const [search, setSearch] = useState(""); const [term, setTerm] = useState(""); const [dialog, setDialog] = useState<"create" | "edit" | null>(null); const [selected, setSelected] = useState<Category>(); const [categoryToDelete, setCategoryToDelete] = useState<Category>(); const [notice, setNotice] = useState<string>();
  const query = useCategories(page, PAGE_SIZE, term); const mutations = useCategoryMutations();
  const close = () => { setDialog(null); setSelected(undefined); };
  const save = (values: CategoryFormValues) => { const options = { onSuccess: close, onError: (error: Error) => setNotice(error.message) }; if (selected) { mutations.update.mutate({ id: selected.id, data: values }, options); } else { mutations.create.mutate(values, options); } };
  const remove = () => { if (!categoryToDelete) return; mutations.remove.mutate(categoryToDelete.id, { onError: (error) => setNotice(error.message), onSuccess: () => setNotice("Category deleted."), onSettled: () => setCategoryToDelete(undefined) }); };
  const error = query.error as ApiError | null; const totalPages = query.data ? Math.max(1, Math.ceil(query.data.total / PAGE_SIZE)) : 1;
  return <div className="p-8"><div className="mb-8 flex flex-wrap items-start justify-between gap-4"><div><Link href="/modules/naive-rag" className="text-sm text-cyan-400">â† Module 01</Link><h1 className="mt-3 text-3xl font-semibold">Categories</h1><p className="mt-2 text-slate-400">Organize the AI-Powered Blog Platform content.</p></div><Button onClick={() => setDialog("create")}><Plus size={16} className="mr-2" /> New category</Button></div>{notice && <div className="mb-4 rounded-md border border-amber-800 bg-amber-950/40 p-3 text-sm text-amber-200">{notice}<button className="ml-3 underline" onClick={() => setNotice(undefined)}>Dismiss</button></div>}<div className="mb-4 flex gap-3"><Input value={search} onChange={(event) => setSearch(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter") { setPage(1); setTerm(search); } }} placeholder="Search categoriesâ€¦" aria-label="Search categories" /><Button variant="outline" onClick={() => { setPage(1); setTerm(search); }}>Search</Button></div><div className="rounded-xl border border-slate-800 bg-slate-900/60">{query.isLoading ? <LoadingPanel label="Loading categories" /> : error ? <div className="p-8 text-rose-300">{error.message}</div> : query.data?.items.length === 0 ? <div className="p-8 text-slate-400">No categories found.</div> : <Table><TableHeader><TableRow><TableHead>Name</TableHead><TableHead>Slug</TableHead><TableHead>Description</TableHead><TableHead>Created</TableHead><TableHead className="text-right">Actions</TableHead></TableRow></TableHeader><TableBody>{query.data?.items.map((category) => <TableRow key={category.id}><TableCell className="font-medium text-slate-100">{category.name}</TableCell><TableCell><Badge>{category.slug}</Badge></TableCell><TableCell>{category.description || "â€”"}</TableCell><TableCell>{date(category.created_at)}</TableCell><TableCell><div className="flex justify-end gap-2"><Button variant="outline" className="h-8 px-2" onClick={() => { setSelected(category); setDialog("edit"); }} aria-label={`Edit ${category.name}`}><Pencil size={14} /></Button><Button variant="outline" className="h-8 px-2 text-rose-300" onClick={() => setCategoryToDelete(category)} aria-label={`Delete ${category.name}`}><Trash2 size={14} /></Button></div></TableCell></TableRow>)}</TableBody></Table>}</div><Pagination page={page} totalPages={totalPages} onChange={setPage} /><Dialog open={dialog !== null} title={dialog === "edit" ? "Edit category" : "Create category"} onClose={close}><CategoryForm initialValues={selected ? { name: selected.name, description: selected.description ?? "" } : undefined} onSubmit={save} submitting={mutations.create.isPending || mutations.update.isPending} onCancel={close} /></Dialog><Dialog open={Boolean(categoryToDelete)} title="Delete category" onClose={() => setCategoryToDelete(undefined)}><p className="text-sm text-slate-300">Delete â€œ{categoryToDelete?.name}â€? Categories containing posts cannot be deleted.</p><div className="mt-6 flex justify-end gap-3"><Button variant="outline" onClick={() => setCategoryToDelete(undefined)}>Cancel</Button><Button className="bg-rose-700 hover:bg-rose-600" onClick={remove} disabled={mutations.remove.isPending}>{mutations.remove.isPending ? "Deletingâ€¦" : "Delete category"}</Button></div></Dialog></div>;
}

function Pagination({ page, totalPages, onChange }: { page: number; totalPages: number; onChange: (page: number) => void }) { return <div className="mt-4 flex items-center justify-end gap-3 text-sm text-slate-400"><span>Page {page} of {totalPages}</span><Button variant="outline" disabled={page <= 1} onClick={() => onChange(page - 1)}>Previous</Button><Button variant="outline" disabled={page >= totalPages} onClick={() => onChange(page + 1)}>Next</Button></div>; }

