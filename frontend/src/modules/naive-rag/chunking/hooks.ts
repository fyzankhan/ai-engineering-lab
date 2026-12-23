import { useMutation, useQuery } from "@tanstack/react-query";
import { getPostChunks, getPostEmbeddings, splitText } from "@/modules/naive-rag/chunking/api";
export const chunkingKeys = { post: (id: string, size: number, overlap: number) => ["naive-rag", "chunks", id, size, overlap] as const };
export function usePostChunks(id: string, size: number, overlap: number, enabled = true) { return useQuery({ queryKey: chunkingKeys.post(id, size, overlap), queryFn: () => getPostChunks(id, size, overlap), enabled: Boolean(id) && enabled }); }
export function useSplitText() { return useMutation({ mutationFn: splitText }); }
export function usePostEmbeddings(id: string, size: number, overlap: number) { return useQuery({ queryKey: ["naive-rag", "embeddings", id, size, overlap], queryFn: () => getPostEmbeddings(id, size, overlap), enabled: Boolean(id) }); }
