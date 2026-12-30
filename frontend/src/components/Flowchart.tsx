/** Dependency-light SVG flowchart: rounded step boxes with arrows. */
export default function Flowchart({ steps }: { steps: string[] }) {
  if (!steps.length) return null;
  const boxW = 520, boxH = 44, gap = 30, pad = 12;
  const height = pad * 2 + steps.length * boxH + (steps.length - 1) * gap;
  const wrap = (text: string) => {
    const words = text.split(' '); const lines: string[] = []; let line = '';
    for (const w of words) {
      if ((line + ' ' + w).trim().length > 62 && line) { lines.push(line); line = w; }
      else line = (line + ' ' + w).trim();
    }
    if (line) lines.push(line);
    return lines.slice(0, 2);
  };
  return (
    <svg role="img" aria-label={`Process flowchart with ${steps.length} steps`}
      viewBox={`0 0 ${boxW + pad * 2} ${height}`} className="mx-auto w-full max-w-xl">
      <defs>
        <marker id="fc-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="#1b3a6b" />
        </marker>
      </defs>
      {steps.map((step, i) => {
        const y = pad + i * (boxH + gap);
        const lines = wrap(step);
        return (
          <g key={i}>
            {i > 0 && <line x1={pad + boxW / 2} y1={y - gap} x2={pad + boxW / 2} y2={y - 4}
              stroke="#1b3a6b" strokeWidth="2" markerEnd="url(#fc-arrow)" />}
            <rect x={pad} y={y} width={boxW} height={boxH} rx="10"
              fill={i === 0 || i === steps.length - 1 ? '#122c52' : '#e8eef7'}
              stroke="#122c52" strokeWidth="1.5" />
            <circle cx={pad + 24} cy={y + boxH / 2} r="12" fill="#f59e0b" />
            <text x={pad + 24} y={y + boxH / 2 + 4} textAnchor="middle" fontSize="12" fontWeight="700" fill="#0b1f3a">{i + 1}</text>
            {lines.map((line, li) => (
              <text key={li} x={pad + 48} y={y + boxH / 2 + (lines.length === 1 ? 4 : li * 14 - 3)}
                fontSize="13" fontWeight="600" fill={i === 0 || i === steps.length - 1 ? '#ffffff' : '#122c52'}>
                {line}
              </text>
            ))}
          </g>
        );
      })}
    </svg>
  );
}
