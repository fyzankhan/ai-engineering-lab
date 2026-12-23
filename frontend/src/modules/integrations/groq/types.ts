export type GroqStatus = { configured: boolean; model: string; provider: string; message: string };
export type GroqModels = { models: string[]; default_model: string };
export type GroqGenerateRequest = { model?: string; system_prompt: string; user_prompt: string; temperature: number; max_tokens: number };
export type GroqGenerateResponse = { request_id: string; response: string; model: string; input_tokens: number | null; output_tokens: number | null; total_tokens: number | null; latency_ms: number; finish_reason: string | null; response_metadata: Record<string, unknown> };
