import { request } from "@/lib/api/client";
import type { GroqGenerateRequest, GroqGenerateResponse, GroqModels, GroqStatus } from "@/modules/integrations/groq/types";
export const getGroqStatus = () => request<GroqStatus>("/api/v1/integrations/groq/status");
export const getGroqModels = () => request<GroqModels>("/api/v1/integrations/groq/models");
export const generateWithGroq = (payload: GroqGenerateRequest) => request<GroqGenerateResponse>("/api/v1/integrations/groq/generate", { method: "POST", body: JSON.stringify(payload) });
