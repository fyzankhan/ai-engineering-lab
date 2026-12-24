export type TextProcessingStatistics = {
  original_character_count: number;
  normalized_character_count: number;
  original_word_count: number;
  normalized_word_count: number;
  paragraph_count: number;
  heading_count: number;
  character_reduction_percentage: number;
  processing_duration_ms: number;
};

export type ProcessedDocument = {
  document_id: string;
  source_type: string;
  source_id: string | null;
  title: string | null;
  raw_content: string;
  normalized_content: string;
  metadata: Record<string, unknown>;
  statistics: TextProcessingStatistics;
  processing_version: string;
  processing_duration_ms: number;
};

export type TextProcessingRequest = {
  raw_content: string;
  document_id?: string;
  source_type?: string;
  source_id?: string;
  title?: string;
  metadata?: Record<string, unknown>;
};
