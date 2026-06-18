"use client";

import { useState } from "react";
import Sidebar from "@/components/Sidebar";
import ChatWindow from "@/components/ChatWindow";

export default function Home() {
  const [selectedChat, setSelectedChat] = useState<string | null>(null);
  const [analyses, setAnalyses] = useState<Record<string, any>>({});
  const [isLoading, setIsLoading] = useState(false);

  return (
    <div className="flex h-screen bg-[#efeae2]">
      {/* Sidebar */}
      <Sidebar
        selectedChat={selectedChat}
        onSelectChat={setSelectedChat}
        analyses={analyses}
        onAnalysesUpdate={setAnalyses}
        isLoading={isLoading}
        onLoadingChange={setIsLoading}
      />

      {/* Main Chat Window */}
      <ChatWindow
        selectedChat={selectedChat}
        analyses={analyses}
        isLoading={isLoading}
      />
    </div>
  );
}
