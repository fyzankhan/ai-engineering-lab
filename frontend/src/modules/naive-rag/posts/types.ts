import type { Category } from "@/modules/naive-rag/categories/types";
import type { IndexingStatus } from "@/modules/naive-rag/indexing/types";
export type Post = { id: string; category_id: string; title: string; slug: string; excerpt: string | null; content: string; status: "draft" | "published"; published_at: string | null; created_at: string; updated_at: string; indexing_status: IndexingStatus; indexed_at: string | null; indexed_chunk_count: number; category: Pick<Category, "id" | "name" | "slug"> };
export type PostListResponse = { items: Post[]; total: number; page: number; page_size: number };

