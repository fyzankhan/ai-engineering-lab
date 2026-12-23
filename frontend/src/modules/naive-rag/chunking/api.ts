import { request } from "@/lib/api/client";
import type { ChunkingResponse } from "@/modules/naive-rag/chunking/types";
import type { EmbeddingResponse } from "@/modules/integrations/embeddings/types";
export function splitText(payload: { text: string; strategy: string; chunk_size: number; chunk_overlap: number }) { return request<ChunkingResponse>("/api/v1/chunking/split", { method: "POST", body: JSON.stringify(payload) }); }
export function getPostChunks(id: string, chunkSize = 500, chunkOverlap = 100) { return request<ChunkingResponse>(`/api/v1/naive-rag/posts/${id}/chunks?chunk_size=${chunkSize}&chunk_overlap=${chunkOverlap}`); }
export function getPostEmbeddings(id: string, chunkSize = 500, chunkOverlap = 100) { return request<EmbeddingResponse>(`/api/v1/naive-rag/posts/${id}/embeddings?chunk_size=${chunkSize}&chunk_overlap=${chunkOverlap}`); }
