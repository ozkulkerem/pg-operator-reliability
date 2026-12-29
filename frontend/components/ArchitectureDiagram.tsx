"use client";

import { useT } from "@/lib/i18n";

function Box({ x, y, w, h, title, sub, strong = false }: { x: number; y: number; w: number; h: number; title: string; sub?: string; strong?: boolean }) {
  const cy = y + h / 2;
  return (
    <g>
      <rect x={x} y={y} width={w} height={h} rx={8} fill="var(--surface)" stroke={strong ? "var(--accent)" : "var(--axis)"} strokeWidth={strong ? 2 : 1.2} />
      <text x={x + w / 2} y={sub ? cy - 3 : cy + 5} textAnchor="middle" fontSize={14} fontWeight={600} fill="var(--ink)">{title}</text>
      {sub && <text x={x + w / 2} y={cy + 15} textAnchor="middle" fontSize={12} fill="var(--ink-2)">{sub}</text>}
    </g>
  );
}

/** The parts of the test bed and what flows between them. Same layout for all three targets. */
export default function ArchitectureDiagram() {
  const { OVERVIEW, TEXT } = useT();
  const A = TEXT.architecture;
  const line = { fill: "none", stroke: "var(--ink-2)", strokeWidth: 1.5, markerEnd: "url(#arch-arrow)" };
  const label = { fontSize: 12, fill: "var(--ink-2)" };
  return (
    <figure>
      <div className="overflow-x-auto">
        <svg viewBox="0 0 860 410" className="w-full min-w-[680px]" role="img" aria-label={OVERVIEW.architecture.caption}>
          <defs>
            <marker id="arch-arrow" viewBox="0 0 8 8" refX={7} refY={4} markerWidth={7} markerHeight={7} orient="auto">
              <path d="M0,0 L8,4 L0,8 z" fill="var(--ink-2)" />
            </marker>
            <marker id="arch-arrow-fault" viewBox="0 0 8 8" refX={7} refY={4} markerWidth={7} markerHeight={7} orient="auto">
              <path d="M0,0 L8,4 L0,8 z" fill="var(--critical)" />
            </marker>
          </defs>

          <rect x={215} y={14} width={635} height={384} rx={12} fill="none" stroke="var(--axis)" strokeDasharray="5 4" />
          <text x={230} y={36} {...label}>{A.cluster}</text>

          <path d="M160,98 L238,98" {...line} />
          <text x={187} y={90} textAnchor="middle" {...label}>{A.writes}</text>
          <path d="M360,98 L428,98" {...line} />
          <path d="M580,82 L688,68" {...line} />
          <path d="M580,104 L688,146" {...line} />
          <text x={632} y={66} textAnchor="middle" {...label}>WAL</text>
          <path d="M580,126 L612,126 L612,300 L688,300" {...line} />
          <text x={620} y={232} {...label}>{A.archive}</text>
          <path d="M550,240 L550,138" {...line} />
          <text x={542} y={224} textAnchor="end" {...label}>{A.watches}</text>
          <path d="M90,255 L90,182 L465,182 L465,138" {...line} stroke="var(--critical)" markerEnd="url(#arch-arrow-fault)" />
          <text x={285} y={175} textAnchor="middle" fontSize={12} fill="var(--critical)">{A.injects}</text>

          <Box x={20} y={70} w={140} h={56} title={A.writer} sub={A.writerSub} />
          <Box x={20} y={255} w={140} h={90} title={A.engine} sub="+ Chaos Mesh" />
          <Box x={240} y={70} w={120} h={56} title="Service" sub={A.serviceSub} />
          <Box x={430} y={60} w={150} h={76} title="Primary" sub="node 1" strong />
          <Box x={690} y={40} w={140} h={56} title="Standby 1" sub="node 2" />
          <Box x={690} y={120} w={140} h={56} title="Standby 2" sub="node 3" />
          <Box x={690} y={262} w={140} h={76} title={A.store} sub={A.storeSub} />

          <rect x={240} y={240} width={340} height={140} rx={8} fill="none" stroke="var(--accent)" strokeWidth={2} />
          <text x={256} y={264} fontSize={14} fontWeight={600} fill="var(--ink)">{A.manager}</text>
          <Box x={254} y={280} w={96} h={84} title="CNPG" sub={A.operator} />
          <Box x={362} y={280} w={96} h={84} title="Percona" sub="Patroni" />
          <Box x={470} y={280} w={96} h={84} title={A.manual} sub={A.manualSub} />
        </svg>
      </div>
      <figcaption className="mt-2 text-sm text-ink-2">{OVERVIEW.architecture.caption}</figcaption>
    </figure>
  );
}
