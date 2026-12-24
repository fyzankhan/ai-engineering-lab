import { request } from "@/lib/api/client";
import type { ProcessedDocument, TextProcessingRequest } from "@/modules/integrations/text-processing/types";

export function normalizeText(payload: TextProcessingRequest) {
  return request<ProcessedDocument>("/api/v1/text-processing/normalize", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
