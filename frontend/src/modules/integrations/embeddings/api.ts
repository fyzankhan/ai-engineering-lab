import { request } from "@/lib/api/client";
import type { EmbeddingResponse, EmbeddingStatus, SimilarityResponse } from "@/modules/integrations/embeddings/types";
export const getEmbeddingStatus = () => request<EmbeddingStatus>("/api/v1/integrations/embeddings/status");
export const embedText = (text: string) => request<EmbeddingResponse>("/api/v1/integrations/embeddings/embed", { method: "POST", body: JSON.stringify({ text }) });
export const compareTexts = (text_a: string, text_b: string) => request<SimilarityResponse>("/api/v1/integrations/embeddings/similarity", { method: "POST", body: JSON.stringify({ text_a, text_b }) });
