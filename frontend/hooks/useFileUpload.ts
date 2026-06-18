import { useState } from "react";

export interface AnalysisResult {
  status: string;
  totalMessages: number;
  totalWords: number;
  mediaShared: number;
  linksShared: number;
  totalUsers: number;
  users: string[];
  topUsers: Array<{ name: string; count: number; percent: number }>;
  metadata: {
    fileName: string;
    uploadedAt: string | null;
  };
}

export function useFileUpload() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const uploadFile = async (file: File): Promise<AnalysisResult | null> => {
    try {
      setLoading(true);
      setError(null);

      const formData = new FormData();
      formData.append("file", file);

      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const response = await fetch(`${apiUrl}/api/analyze`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Failed to analyze chat");
      }

      const data = await response.json() as AnalysisResult;
      return data;
    } catch (err) {
      const errorMsg =
        err instanceof Error ? err.message : "An unknown error occurred";
      setError(errorMsg);
      return null;
    } finally {
      setLoading(false);
    }
  };

  return { uploadFile, loading, error };
}
