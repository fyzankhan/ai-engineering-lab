import { useMutation, useQuery } from "@tanstack/react-query";
import { generateWithGroq, getGroqModels, getGroqStatus } from "@/modules/integrations/groq/api";
import type { GroqGenerateRequest } from "@/modules/integrations/groq/types";
export const groqKeys = { status: ["integrations", "groq", "status"] as const, models: ["integrations", "groq", "models"] as const };
export function useGroqStatus() { return useQuery({ queryKey: groqKeys.status, queryFn: getGroqStatus }); }
export function useGroqModels() { return useQuery({ queryKey: groqKeys.models, queryFn: getGroqModels }); }
export function useGroqGeneration() { return useMutation({ mutationFn: (payload: GroqGenerateRequest) => generateWithGroq(payload) }); }
