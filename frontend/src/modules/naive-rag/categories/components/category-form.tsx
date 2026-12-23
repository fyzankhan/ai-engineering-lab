"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { categorySchema, type CategoryFormValues } from "@/modules/naive-rag/categories/schemas";

export function CategoryForm({ initialValues, onSubmit, submitting, onCancel }: { initialValues?: CategoryFormValues; onSubmit: (values: CategoryFormValues) => void; submitting: boolean; onCancel: () => void }) {
  const { register, handleSubmit, reset, formState: { errors } } = useForm<CategoryFormValues>({ resolver: zodResolver(categorySchema), defaultValues: initialValues ?? { name: "", description: "" } });
  useEffect(() => { reset(initialValues ?? { name: "", description: "" }); }, [initialValues, reset]);
  return <form onSubmit={handleSubmit(onSubmit)} className="space-y-4"><div><label htmlFor="category-name" className="mb-1 block text-sm text-slate-300">Name</label><Input id="category-name" {...register("name")} autoFocus />{errors.name && <p className="mt-1 text-xs text-rose-300">{errors.name.message}</p>}</div><div><label htmlFor="category-description" className="mb-1 block text-sm text-slate-300">Description</label><Textarea id="category-description" {...register("description")} placeholder="Optional description" /></div><div className="flex justify-end gap-3"><Button type="button" variant="outline" onClick={onCancel}>Cancel</Button><Button type="submit" disabled={submitting}>{submitting ? "Saving…" : "Save category"}</Button></div></form>;
}

