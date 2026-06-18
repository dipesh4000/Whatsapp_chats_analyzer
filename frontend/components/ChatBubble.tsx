"use client";

interface ChatBubbleProps {
  message: {
    type: "system" | "stat" | "user-stat";
    text?: string;
    stat?: string;
    value?: number;
    label?: string;
    icon?: string;
    name?: string;
    percent?: number;
    count?: number;
    messageCount?: number;
    wordCount?: number;
    mediaCount?: number;
    avgWordsPerMessage?: number;
  };
}

export default function ChatBubble({ message }: ChatBubbleProps) {
  if (message.type === "system") {
    return (
      <div className="flex justify-center py-3">
        <div className="bg-white text-[#111b21] px-6 py-3 rounded-2xl text-sm shadow-sm max-w-lg text-center border border-[#e5e7eb]">
          {message.text}
        </div>
      </div>
    );
  }

  if (message.type === "stat") {
    return (
      <div className="flex justify-end mb-3">
        <div
          className="bg-[#d9fdd3] text-[#111b21] px-5 py-4 rounded-2xl max-w-xs shadow-sm"
          style={{
            borderRadius: "18px 18px 4px 18px",
          }}
        >
          <div className="flex items-center gap-3">
            {message.icon && <span className="text-3xl">{message.icon}</span>}
            <div>
              <div className="text-4xl font-bold leading-none">{message.value}</div>
              <div className="text-xs text-[#667781] mt-1">{message.label}</div>
            </div>
          </div>
          <div className="text-xs text-[#53bdeb] mt-3 font-semibold">✓✓</div>
        </div>
      </div>
    );
  }

  if (message.type === "user-stat") {
    const userInitial = (message.name || "?").charAt(0).toUpperCase();
    const percent = message.percent || 0;
    
    return (
      <div className="flex justify-start mb-2">
        <div
          className="bg-white text-[#111b21] px-4 py-3 rounded-2xl max-w-sm w-full"
          style={{
            borderRadius: "18px 18px 18px 4px",
          }}
        >
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-[#00a884] rounded-full flex items-center justify-center text-white font-bold flex-shrink-0">
              {userInitial}
            </div>
            <div className="flex-1 min-w-0">
              <h4 className="font-semibold text-[#111b21] truncate">{message.name}</h4>
              <div className="flex items-center gap-2 mt-1">
                <div className="flex-1 h-2 bg-[#e5e7eb] rounded-full overflow-hidden">
                  <div
                    className="h-full bg-[#00a884] transition-all"
                    style={{ width: `${percent}%` }}
                  />
                </div>
                <span className="text-xs font-semibold text-[#667781] whitespace-nowrap">
                  {percent.toFixed(1)}%
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return null;
}
