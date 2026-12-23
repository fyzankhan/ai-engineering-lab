import { request } from "@/lib/api/client";
import type { IndexingMetadata } from "@/modules/naive-rag/indexing/types";
export function getIndexingStatus(id: string) { return request<IndexingMetadata>(`/api/v1/naive-rag/posts/${id}/indexing`); }
