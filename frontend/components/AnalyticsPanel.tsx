"use client";

import { AnalysisResult } from "@/hooks/useFileUpload";
import ChatBubble from "./ChatBubble";

interface AnalyticsPanelProps {
  analysis: AnalysisResult;
}

export default function AnalyticsPanel({ analysis }: AnalyticsPanelProps) {
  // Generate messages for display
  const messages: any[] = [
    {
      type: "system",
      text: `✓ Analysis Complete: ${analysis.totalMessages} messages found`,
    },
  ];

  // Add individual stat cards
  const stats = [
    {
      stat: "totalMessages",
      value: analysis.totalMessages,
      label: "Total Messages",
      icon: "💬",
    },
    {
      stat: "totalWords",
      value: analysis.totalWords,
      label: "Total Words",
      icon: "📝",
    },
    {
      stat: "mediaShared",
      value: analysis.mediaShared || 0,
      label: "Media Files",
      icon: "🖼️",
    },
    {
      stat: "linksShared",
      value: analysis.linksShared || 0,
      label: "Links Shared",
      icon: "🔗",
    },
    {
      stat: "totalUsers",
      value: analysis.totalUsers,
      label: "Participants",
      icon: "👥",
    },
  ];

  stats.forEach((stat) => {
    messages.push({
      type: "stat",
      stat: stat.stat,
      value: stat.value,
      label: stat.label,
      icon: stat.icon,
    });
  });

  // Add top users section
  if (analysis.topUsers && analysis.topUsers.length > 0) {
    messages.push({
      type: "system",
      text: "📊 Most Active Participants",
    });

    analysis.topUsers.slice(0, 10).forEach((user: any) => {
      messages.push({
        type: "user-stat",
        name: user.name,
        percent: user.percent,
        count: user.count,
      });
    });
  }

  return (
    <>
      {messages.map((message, index) => (
        <ChatBubble key={index} message={message} />
      ))}
    </>
  );
}
