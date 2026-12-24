import { request } from "@/lib/api/client";
import type { IndexingMetadata } from "@/modules/naive-rag/indexing/types";
import type { ProcessedDocument } from "@/modules/integrations/text-processing/types";
export function getIndexingStatus(id: string) { return request<IndexingMetadata>(`/api/v1/naive-rag/posts/${id}/indexing`); }
export function getPostProcessedContent(id: string) { return request<ProcessedDocument>(`/api/v1/naive-rag/posts/${id}/processed-content`); }
