import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createCategory, deleteCategory, listCategories, updateCategory } from "@/modules/naive-rag/categories/api";
import type { CategoryFormValues } from "@/modules/naive-rag/categories/schemas";

export const categoryKeys = { all: ["naive-rag", "categories"] as const, list: (page: number, pageSize: number, search: string) => ["naive-rag", "categories", { page, pageSize, search }] as const };
export function useCategories(page: number, pageSize: number, search: string) { return useQuery({ queryKey: categoryKeys.list(page, pageSize, search), queryFn: () => listCategories({ page, pageSize, search }) }); }
export function useCategoryMutations() { const queryClient = useQueryClient(); const invalidate = () => queryClient.invalidateQueries({ queryKey: categoryKeys.all }); return { create: useMutation({ mutationFn: (data: CategoryFormValues) => createCategory(data), onSuccess: invalidate }), update: useMutation({ mutationFn: ({ id, data }: { id: string; data: CategoryFormValues }) => updateCategory(id, data), onSuccess: invalidate }), remove: useMutation({ mutationFn: deleteCategory, onSuccess: invalidate }) }; }

