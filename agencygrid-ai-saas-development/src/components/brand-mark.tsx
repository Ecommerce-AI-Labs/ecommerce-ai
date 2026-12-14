export function BrandMark({ size = 30 }: { size?: number }) {
  return (
    <svg aria-hidden="true" width={size} height={size} viewBox="0 0 32 32" fill="none" className="brand-mark shrink-0">
      <rect x="1" y="1" width="30" height="30" rx="9" fill="#102331" stroke="rgba(137,220,229,.28)" />
      <path d="M8 8h6v6H8zM18 8h6v6h-6zM8 18h6v6H8z" fill="#72E3D3" />
      <path d="M18 18h6v6h-6z" fill="#B5F5E9" />
      <path d="M16 8v16M8 16h16" stroke="#122A36" strokeWidth="1.2" opacity=".6" />
    </svg>
  );
}
