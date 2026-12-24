// src/lib/analysis.ts

export interface AnalysisResult {
  risk_score: number;
  verdict: string;
  explanation: string;
  detected_language: string;
  suspicious_phrases: string[];
  indicators: {
    financial_scam: boolean;
    urgency: boolean;
    authority_impersonation: boolean;
    emotional_triggers: boolean;
    suspicious_links: boolean;
    fake_news: boolean;
  };
}

export interface ScanHistoryItem {
  id: string;
  text: string;
  result: AnalysisResult;
  timestamp: number;
}

export const API_BASE =
  import.meta.env.VITE_API_URL || "https://muqadasilyas-misinfo-shield.hf.space";

async function request(path: string, init: RequestInit) {
  const res = await fetch(`${API_BASE}${path}`, init).catch(() => {
    throw new Error("Cannot reach the server. Check your internet and try again.");
  });
  const data = await res.json().catch(() => null);
  if (!res.ok || !data) {
    throw new Error(
      typeof data?.detail === "string" ? data.detail : "Something went wrong. Please try again."
    );
  }
  return data;
}

function upload(path: string, file: File) {
  const body = new FormData();
  body.append("file", file);
  return request(path, { method: "POST", body });
}

export function analyzeText(text: string): Promise<AnalysisResult> {
  return request("/analyze/text", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
}

export function analyzeImage(file: File): Promise<{ extracted_text: string; result: AnalysisResult }> {
  return upload("/analyze/image", file);
}

export function analyzeVoice(file: File): Promise<{ transcription: string; result: AnalysisResult }> {
  return upload("/analyze/voice", file);
}



export const EXAMPLE_MESSAGES: Record<string, string> = {
  "Banking Scam":
    "URGENT: Your JazzCash account has been compromised! Send your PIN immediately.",
  "Fake News":
    "BREAKING: Pakistan government announces free laptops for all citizens.",
  "Religious Bait":
    "Forward this message and Allah will bless you.",
  "Prize Scam":
    "Congratulations! You have won Rs. 50,000. Send processing fee now.",
};
