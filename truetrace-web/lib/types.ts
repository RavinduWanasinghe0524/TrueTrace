export interface DetectorResult {
  detector: string;
  result: 'Pass' | 'Fail' | 'Warning';
  details: string;
  score: number;
}

export interface AnalysisResult {
    aiOriginModelUnavailable?: boolean;
  results: DetectorResult[];
  finalScore: number;
  verdict?: string;
  isAiGenerated?: boolean;
  category?: 'ai_generated' | 'document_tampered' | 'manipulated_image' | 'authentic' | 'general' | string;
  confidence?: number;
  summary?: string;
  provenance?: {
    status: 'verified' | 'untrusted' | 'invalid' | 'missing' | 'unavailable';
    message: string;
    declaresAiGeneration?: boolean;
  };
  debugImages?: {
    ela: string;
    noiseMap: string;
  } | null;
}

export type InvestigationPurpose = 'product' | 'damage' | 'receipt' | 'general';
