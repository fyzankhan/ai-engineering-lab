import { useQuery } from "@tanstack/react-query";
import { getIndexingStatus } from "@/modules/naive-rag/indexing/api";
export const indexingKeys = { detail: (id: string) => ["naive-rag", "indexing", id] as const };
export function useIndexingStatus(id: string) { return useQuery({ queryKey: indexingKeys.detail(id), queryFn: () => getIndexingStatus(id), enabled: Boolean(id) }); }
