import { useMutation, useQuery } from "@tanstack/react-query";
import { compareTexts, embedText, getEmbeddingStatus } from "@/modules/integrations/embeddings/api";
export const embeddingKeys = { status: ["integrations", "embeddings", "status"] as const };
export function useEmbeddingStatus() { return useQuery({ queryKey: embeddingKeys.status, queryFn: getEmbeddingStatus }); }
export function useEmbedText() { return useMutation({ mutationFn: embedText }); }
export function useCompareTexts() { return useMutation({ mutationFn: ({ textA, textB }: { textA: string; textB: string }) => compareTexts(textA, textB) }); }
