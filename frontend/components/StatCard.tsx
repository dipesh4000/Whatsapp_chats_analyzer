"use client";

interface StatCardProps {
  icon: string;
  label: string;
  value: number | string;
  secondaryLabel?: string;
  secondaryValue?: number | string;
}

export default function StatCard({
  icon,
  label,
  value,
  secondaryLabel,
  secondaryValue,
}: StatCardProps) {
  return (
    <div
      className="bg-white text-[#111b21] px-4 py-3 rounded-2xl mb-2"
      style={{
        borderRadius: "18px 18px 18px 4px",
      }}
    >
      <div className="flex items-start gap-3">
        <div className="text-3xl">{icon}</div>
        <div className="flex-1">
          <p className="text-sm text-[#667781] font-medium">{label}</p>
          <p className="text-2xl font-bold text-[#111b21] leading-tight">
            {value}
          </p>
          {secondaryLabel && secondaryValue && (
            <p className="text-xs text-[#667781] mt-1">
              {secondaryLabel}: {secondaryValue}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
