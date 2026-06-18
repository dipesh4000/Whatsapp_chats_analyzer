"use client";

import { useRef, useEffect, useState } from "react";
import { Search, Phone, Video, MoreVertical } from "lucide-react";
import ChatBubble from "./ChatBubble";
import AnalyticsPanel from "./AnalyticsPanel";

interface ChatWindowProps {
  selectedChat: string | null;
  analyses: Record<string, any>;
  isLoading: boolean;
}

export default function ChatWindow({
  selectedChat,
  analyses,
  isLoading,
}: ChatWindowProps) {
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [displayedMessages, setDisplayedMessages] = useState<any[]>([]);

  const selectedAnalysis = selectedChat ? analyses[selectedChat] : null;

  useEffect(() => {
    if (!selectedAnalysis) {
      setDisplayedMessages([
        {
          type: "system",
          text: "👋 Welcome! Upload a WhatsApp chat to get started with analysis.",
        },
        {
          type: "system",
          text: "📝 Make sure your chat is exported as a text file (.txt)",
        },
        {
          type: "system",
          text: "🔍 Once uploaded, you'll see detailed statistics and insights about your conversations.",
        },
      ]);
    }
  }, [selectedAnalysis]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [displayedMessages]);

  return (
    <div className="flex-1 flex flex-col bg-[#efeae2] h-screen">
      {/* Header */}
      {selectedAnalysis ? (
        <div className="p-4 bg-[#00a884] text-white flex items-center justify-between border-b border-[#e5e7eb]">
          <div>
            <h2 className="font-semibold text-lg">Chat Analysis</h2>
            <p className="text-sm opacity-90">Analysis ready</p>
          </div>
          <div className="flex gap-3">
            <button className="p-2 hover:bg-[#00896f] rounded-full transition-colors">
              <Search size={20} />
            </button>
            <button className="p-2 hover:bg-[#00896f] rounded-full transition-colors">
              <Phone size={20} />
            </button>
            <button className="p-2 hover:bg-[#00896f] rounded-full transition-colors">
              <Video size={20} />
            </button>
            <button className="p-2 hover:bg-[#00896f] rounded-full transition-colors">
              <MoreVertical size={20} />
            </button>
          </div>
        </div>
      ) : (
        <div className="p-4 bg-[#f0f2f5] text-[#111b21] flex items-center justify-between border-b border-[#e5e7eb]">
          <h2 className="font-semibold text-lg">WhatsApp Chat Analyzer</h2>
        </div>
      )}

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-6 flex flex-col gap-4">
        {isLoading ? (
          <div className="flex items-center justify-center h-full">
            <div className="flex flex-col items-center gap-4">
              <div className="w-16 h-16 border-4 border-[#00a884] border-t-transparent rounded-full animate-spin"></div>
              <p className="text-[#667781] text-lg">Processing your chat...</p>
            </div>
          </div>
        ) : selectedAnalysis ? (
          <>
            <AnalyticsPanel analysis={selectedAnalysis} />
            <div ref={messagesEndRef} />
          </>
        ) : (
          <div className="flex flex-col gap-8 justify-center items-center h-full">
            {displayedMessages.map((message, index) => (
              <ChatBubble key={index} message={message} />
            ))}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input Area */}
      {selectedAnalysis && (
        <div className="p-4 bg-[#f0f2f5] border-t border-[#e5e7eb] flex items-end gap-3">
          <button className="p-3 text-[#00a884] hover:bg-[#e5e7eb] rounded-full transition-colors">
            <span className="text-2xl">📎</span>
          </button>
          <div className="flex-1 bg-white rounded-2xl flex items-center px-4 py-2">
            <input
              type="text"
              placeholder="Ask a question about the chat..."
              className="flex-1 bg-transparent outline-none text-[#111b21] placeholder-[#667781]"
              disabled
            />
          </div>
          <button className="p-3 text-[#00a884] hover:bg-[#e5e7eb] rounded-full transition-colors">
            <span className="text-2xl">🎤</span>
          </button>
        </div>
      )}
    </div>
  );
}
