export default function Ring({ value, size = 64, stroke = 6, color = 'var(--accent)', label }) {
  const r = (size - stroke) / 2
  const c = 2 * Math.PI * r
  const v = Math.max(0, Math.min(100, value || 0))
  return (
    <div className="ring" style={{ width: size, height: size }}>
      <svg width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={r} className="ring-bg" strokeWidth={stroke} />
        <circle cx={size / 2} cy={size / 2} r={r} className="ring-fg" strokeWidth={stroke} stroke={color}
                strokeDasharray={c} strokeDashoffset={c * (1 - v / 100)} />
      </svg>
      <span>{label ?? `${Math.round(v)}%`}</span>
    </div>
  )
}
