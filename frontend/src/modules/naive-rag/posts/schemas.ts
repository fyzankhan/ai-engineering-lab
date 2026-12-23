import { z } from "zod";

export const postSchema = z.object({ category_id: z.string().uuid("Select a category"), title: z.string().trim().min(1, "Title is required").max(255, "Title must be 255 characters or fewer"), excerpt: z.string().optional(), content: z.string().trim().min(1, "Content is required") });
export type PostFormValues = z.infer<typeof postSchema>;

