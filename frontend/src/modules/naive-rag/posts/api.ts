import { request } from "@/lib/api/client";
import type { PostFormValues } from "@/modules/naive-rag/posts/schemas";
import type { Post, PostListResponse } from "@/modules/naive-rag/posts/types";
import type { CategoryListResponse } from "@/modules/naive-rag/categories/types";

export function listPosts(params: { page: number; pageSize: number; search?: string; categoryId?: string; status?: "draft" | "published"; indexingStatus?: string }) { const query = new URLSearchParams({ page: String(params.page), page_size: String(params.pageSize) }); if (params.search) query.set("search", params.search); if (params.categoryId) query.set("category_id", params.categoryId); if (params.status) query.set("status", params.status); if (params.indexingStatus) query.set("indexing_status", params.indexingStatus); return request<PostListResponse>(`/api/v1/naive-rag/posts?${query}`); }
export function getPost(id: string) { return request<Post>(`/api/v1/naive-rag/posts/${id}`); }
export function createPost(data: PostFormValues) { return request<Post>("/api/v1/naive-rag/posts", { method: "POST", body: JSON.stringify(data) }); }
export function updatePost(id: string, data: PostFormValues) { return request<Post>(`/api/v1/naive-rag/posts/${id}`, { method: "PATCH", body: JSON.stringify(data) }); }
export function deletePost(id: string) { return request<void>(`/api/v1/naive-rag/posts/${id}`, { method: "DELETE" }); }
export function publishPost(id: string) { return request<Post>(`/api/v1/naive-rag/posts/${id}/publish`, { method: "POST" }); }
export function unpublishPost(id: string) { return request<Post>(`/api/v1/naive-rag/posts/${id}/unpublish`, { method: "POST" }); }
export function listPublicPosts(params: { page: number; pageSize: number; search?: string; categoryId?: string }) { const query = new URLSearchParams({ page: String(params.page), page_size: String(params.pageSize) }); if (params.search) query.set("search", params.search); if (params.categoryId) query.set("category_id", params.categoryId); return request<PostListResponse>(`/api/v1/naive-rag/blog/posts?${query}`); }
export function getPublicPost(slug: string) { return request<Post>(`/api/v1/naive-rag/blog/posts/${slug}`); }
export function listPublicCategories() { return request<CategoryListResponse>("/api/v1/naive-rag/blog/categories"); }

