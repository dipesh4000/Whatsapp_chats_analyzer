"use client";

import { useState, useRef } from "react";
import { Plus, Menu, Search, Settings } from "lucide-react";
import { useFileUpload } from "@/hooks/useFileUpload";

interface SidebarProps {
  selectedChat: string | null;
  onSelectChat: (chatId: string) => void;
  analyses: Record<string, any>;
  onAnalysesUpdate: (analyses: Record<string, any>) => void;
  isLoading: boolean;
  onLoadingChange: (loading: boolean) => void;
}

export default function Sidebar({
  selectedChat,
  onSelectChat,
  analyses,
  onAnalysesUpdate,
  isLoading,
  onLoadingChange,
}: SidebarProps) {
  const [chats, setChats] = useState<Array<{ id: string; name: string; preview: string }>>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { uploadFile, loading: uploadLoading, error: uploadError } = useFileUpload();

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      onLoadingChange(true);
      const fileName = file.name.replace(/\.[^/.]+$/, "");
      const chatId = `${fileName}-${Date.now()}`;

      // Upload using the hook
      const analysis = await uploadFile(file);

      if (!analysis) {
        throw new Error(uploadError || "Failed to analyze chat");
      }

      // Update state
      setChats([
        {
          id: chatId,
          name: fileName,
          preview: `${analysis.totalMessages} messages, ${analysis.totalUsers} users`,
        },
        ...chats,
      ]);

      onAnalysesUpdate({
        ...analyses,
        [chatId]: analysis,
      });

      onSelectChat(chatId);
    } catch (error) {
      console.error("Error processing chat:", error);
      alert(
        `Failed to process chat file: ${error instanceof Error ? error.message : "Unknown error"}`
      );
    } finally {
      onLoadingChange(false);
    }

    // Reset file input
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const filteredChats = chats.filter((chat) =>
    chat.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="w-1/3 flex flex-col bg-[#f0f2f5] border-r border-[#e5e7eb] h-screen">
      {/* Header */}
      <div className="p-4 flex items-center justify-between bg-[#f0f2f5] border-b border-[#e5e7eb] sticky top-0">
        <h1 className="text-xl font-bold text-[#111b21]">Chats</h1>
        <div className="flex gap-1">
          <button className="p-2 hover:bg-[#e5e7eb] rounded-full transition-colors" title="Menu">
            <Menu size={20} className="text-[#667781]" />
          </button>
          <button className="p-2 hover:bg-[#e5e7eb] rounded-full transition-colors" title="Settings">
            <Settings size={20} className="text-[#667781]" />
          </button>
        </div>
      </div>

      {/* New Chat Button */}
      <div className="p-4 border-b border-[#e5e7eb]">
        <input
          type="file"
          ref={fileInputRef}
          onChange={handleFileUpload}
          accept=".txt"
          className="hidden"
        />
        <button
          onClick={() => fileInputRef.current?.click()}
          disabled={uploadLoading}
          className="w-full flex items-center justify-center gap-2 bg-[#00a884] text-white font-semibold py-3 px-4 rounded-lg hover:bg-[#009973] transition-colors disabled:opacity-60 shadow-sm"
        >
          <Plus size={20} />
          {uploadLoading ? "Processing..." : "Upload Chat"}
        </button>
      </div>

      {/* Search Bar */}
      <div className="p-4 border-b border-[#e5e7eb]">
        <div className="flex items-center bg-white rounded-full px-4 py-3 border border-[#e5e7eb] shadow-sm">
          <Search size={18} className="text-[#667781]" />
          <input
            type="text"
            placeholder="Search or start new chat"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="ml-2 flex-1 bg-transparent outline-none text-[#111b21] placeholder-[#667781]"
          />
        </div>
      </div>

      {/* Chat List */}
      <div className="flex-1 overflow-y-auto">
        {filteredChats.length === 0 ? (
          <div className="p-4 text-center text-[#667781]">
            {chats.length === 0 ? "Upload a WhatsApp chat to begin" : "No chats found"}
          </div>
        ) : (
          filteredChats.map((chat) => (
            <div
              key={chat.id}
              onClick={() => onSelectChat(chat.id)}
              className={`p-3 border-b border-[#e5e7eb] cursor-pointer transition-colors ${
                selectedChat === chat.id
                  ? "bg-[#e5e7eb]"
                  : "hover:bg-[#f5f5f5]"
              }`}
            >
              <div className="flex items-center gap-3">
                <div className="w-12 h-12 bg-[#00a884] rounded-full flex items-center justify-center text-white font-bold">
                  {chat.name.charAt(0).toUpperCase()}
                </div>
                <div className="flex-1 min-w-0">
                  <h3 className="font-medium text-[#111b21] truncate">
                    {chat.name}
                  </h3>
                  <p className="text-sm text-[#667781] truncate">
                    {chat.preview}
                  </p>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}


