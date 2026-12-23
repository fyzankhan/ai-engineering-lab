import { request } from "@/lib/api/client";
import type { Category, CategoryListResponse } from "@/modules/naive-rag/categories/types";
import type { CategoryFormValues } from "@/modules/naive-rag/categories/schemas";

export function listCategories(params: { page: number; pageSize: number; search?: string }) { const query = new URLSearchParams({ page: String(params.page), page_size: String(params.pageSize) }); if (params.search) query.set("search", params.search); return request<CategoryListResponse>(`/api/v1/naive-rag/categories?${query}`); }
export function createCategory(data: CategoryFormValues) { return request<Category>("/api/v1/naive-rag/categories", { method: "POST", body: JSON.stringify(data) }); }
export function updateCategory(id: string, data: CategoryFormValues) { return request<Category>(`/api/v1/naive-rag/categories/${id}`, { method: "PATCH", body: JSON.stringify(data) }); }
export function deleteCategory(id: string) { return request<void>(`/api/v1/naive-rag/categories/${id}`, { method: "DELETE" }); }

