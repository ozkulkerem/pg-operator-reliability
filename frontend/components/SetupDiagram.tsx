"use client";

import { useT } from "@/lib/i18n";

// Test setup (Aim and method page), drawn in the style of ArchitectureDiagram.
// Facts: METHOD.setup items, deploy/kind-config.yaml (ports), deploy/backup/rustfs.yaml and
// deploy/monitoring/*.yaml (control-plane placement).

function Box({ x, y, w, h, title, sub, sub2, strong = false, small = false }: {
  x: number; y: number; w: number; h: number; title: string; sub?: string; sub2?: string; strong?: boolean; small?: boolean;
}) {
  const lines = [sub, sub2].filter(Boolean) as string[];
  const cy = y + h / 2 - (lines.length * 15) / 2;
  return (
    <g>
      <rect x={x} y={y} width={w} height={h} rx={8} fill="var(--surface)" stroke={strong ? "var(--accent)" : "var(--axis)"} strokeWidth={strong ? 2 : 1.2} />
      <text x={x + w / 2} y={cy + 5} textAnchor="middle" fontSize={small ? 13 : 14} fontWeight={600} fill="var(--ink)">{title}</text>
      {lines.map((l, i) => (
        <text key={i} x={x + w / 2} y={cy + 21 + i * 15} textAnchor="middle" fontSize={small ? 11 : 12} fill="var(--ink-2)">{l}</text>
      ))}
    </g>
  );
}

export default function SetupDiagram() {
  const S = useT().TEXT.setup;
  const line = { fill: "none", stroke: "var(--ink-2)", strokeWidth: 1.5, markerEnd: "url(#setup-arrow)" };
  const label = { fontSize: 12, fill: "var(--ink-2)" };
  const group = { fill: "none", stroke: "var(--axis)", strokeDasharray: "5 4" };
  return (
    <figure>
      <div className="overflow-x-auto">
        <svg viewBox="0 0 890 448" className="w-full min-w-[700px]" role="img" aria-label={S.caption}>
          <defs>
            <marker id="setup-arrow" viewBox="0 0 8 8" refX={7} refY={4} markerWidth={7} markerHeight={7} orient="auto">
              <path d="M0,0 L8,4 L0,8 z" fill="var(--ink-2)" />
            </marker>
            <marker id="setup-arrow-fault" viewBox="0 0 8 8" refX={7} refY={4} markerWidth={7} markerHeight={7} orient="auto">
              <path d="M0,0 L8,4 L0,8 z" fill="var(--critical)" />
            </marker>
          </defs>

          {/* the computer */}
          <rect x={10} y={14} width={255} height={424} rx={12} {...group} />
          <text x={24} y={36} {...label}>{S.host}</text>
          <Box x={28} y={50} w={210} h={50} title={S.browser} sub={S.browserSub} />
          <Box x={28} y={126} w={210} h={50} title={S.panel} sub="Next.js · :3000" />
          <Box x={28} y={202} w={210} h={50} title="API" sub="FastAPI · :8000" />
          <Box x={28} y={282} w={210} h={110} title={S.engine} sub={S.engineSub1} sub2={S.engineSub2} strong />
          <path d="M133,100 L133,124" {...line} />
          <path d="M133,176 L133,200" {...line} />
          <path d="M133,252 L133,280" {...line} />

          {/* the kind cluster */}
          <rect x={290} y={14} width={596} height={424} rx={12} {...group} />
          <text x={304} y={36} {...label}>{S.cluster}</text>

          {/* control-plane node */}
          <rect x={302} y={46} width={574} height={100} rx={10} fill="none" stroke="var(--axis)" />
          <text x={314} y={64} {...label}>{S.controlPlane}</text>
          <Box x={314} y={72} w={102} h={62} title={S.operator} sub="CNPG / Percona" small />
          <Box x={426} y={72} w={102} h={62} title="Chaos Mesh" sub={S.chaosSub} small />
          <Box x={538} y={72} w={102} h={62} title="Prometheus" sub=":19090" small />
          <Box x={650} y={72} w={102} h={62} title="Grafana" sub=":13000" small />
          <Box x={762} y={72} w={102} h={62} title="RustFS" sub={S.storeSub} small />

          {/* Service */}
          <Box x={314} y={176} w={136} h={48} title="Service" sub="NodePort 15432" small />

          {/* worker nodes */}
          <rect x={302} y={250} width={574} height={150} rx={10} fill="none" stroke="var(--axis)" />
          <text x={314} y={268} {...label}>{S.workers}</text>
          <Box x={314} y={278} w={160} h={70} title="Primary" sub={S.node(1)} strong />
          <Box x={508} y={278} w={160} h={70} title="Standby" sub={S.node(2)} />
          <Box x={702} y={278} w={160} h={70} title="Standby" sub={S.node(3)} />

          {/* writer -> Service -> primary */}
          <path d="M238,300 L272,300 L272,200 L312,200" {...line} />
          <text x={280} y={192} {...label}>{S.writes}</text>
          <path d="M382,224 L382,276" {...line} />

          {/* operator manages the cluster */}
          <path d="M365,134 L365,160 L470,160 L470,276" {...line} />
          <text x={478} y={214} {...label}>{S.manages}</text>

          {/* WAL to the standbys */}
          <path d="M394,348 L394,372 L782,372 L782,350" {...line} />
          <path d="M588,372 L588,350" {...line} />
          <text x={600} y={390} {...label}>WAL</text>

          {/* backups and WAL archive */}
          <path d="M813,250 L813,136" {...line} />
          <text x={805} y={200} textAnchor="end" {...label}>{S.archive}</text>

          {/* faults */}
          <path d="M238,336 L312,336" {...line} stroke="var(--critical)" markerEnd="url(#setup-arrow-fault)" />
          <text x={133} y={412} textAnchor="middle" fontSize={12} fill="var(--critical)">{S.fault1}</text>
          <text x={133} y={427} textAnchor="middle" fontSize={12} fill="var(--critical)">{S.fault2}</text>
        </svg>
      </div>
      <figcaption className="mt-2 text-sm text-ink-2">{S.caption}</figcaption>
    </figure>
  );
}
