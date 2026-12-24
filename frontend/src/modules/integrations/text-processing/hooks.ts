import { useMutation } from "@tanstack/react-query";

import { normalizeText } from "@/modules/integrations/text-processing/api";

export function useNormalizeText() {
  return useMutation({ mutationFn: normalizeText });
}
