import { z } from "zod";

export const categorySchema = z.object({ name: z.string().trim().min(1, "Name is required").max(100, "Name must be 100 characters or fewer"), description: z.string().optional() });
export type CategoryFormValues = z.infer<typeof categorySchema>;

