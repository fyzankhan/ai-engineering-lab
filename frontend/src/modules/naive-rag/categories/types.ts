export type Category = { id: string; name: string; slug: string; description: string | null; created_at: string; updated_at: string };
export type CategoryListResponse = { items: Category[]; total: number; page: number; page_size: number };

