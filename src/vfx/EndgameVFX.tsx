import React from "react";
import { BoltPath } from "../puppets/PuppetPrimitives";

export const LightningWebSVG: React.FC<{
  x0: number;
  y0: number;
  x1: number;
  y1: number;
  t: number;
}> = ({ x0, y0, x1, y1, t }) => {
  const dx = x1 - x0;
  const dy = y1 - y0;
  const len = Math.hypot(dx, dy);
  const angle = (Math.atan2(dy, dx) * 180) / Math.PI;
  const step = Math.floor(t * 24);

  return (
    <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <g transform={`translate(${x0}, ${y0}) rotate(${angle})`}>
        <rect x={0} y={-22} width={len} height={44} rx={22} fill="#38bdf8" opacity={0.28} />
        <path d={`M 0 0 Q ${len * 0.25} -18, ${len * 0.5} 0 T ${len} 0`} fill="none" stroke="#f8fafc" strokeWidth={6} strokeLinecap="round" />
        <path d={`M 0 0 Q ${len * 0.25} 18, ${len * 0.5} 0 T ${len} 0`} fill="none" stroke="#e2e8f0" strokeWidth={4.5} strokeLinecap="round" />
        {Array.from({ length: 7 }, (_, i) => {
          const rx = ((i + 1) / 8) * len;
          return <line key={i} x1={rx} y1={-12} x2={rx} y2={12} stroke="#ffffff" strokeWidth={2.5} opacity={0.85} />;
        })}
        <BoltPath seed={step + 1} x0={0} y0={0} x1={len} y1={0} spread={22} width={3.4} />
        <BoltPath seed={step + 5} x0={0} y0={0} x1={len} y1={4} spread={18} width={2.2} />
        <g transform={`translate(${len}, 0)`}>
          <circle r={34} fill="#38bdf8" opacity={0.45} />
          <polygon points="-42,0 -10,-12 0,-42 12,-10 42,0 10,12 0,42 -12,10" fill="#e0fcff" />
        </g>
      </g>
    </svg>
  );
};

export const SkyLightningStrikeSVG: React.FC<{
  targetX: number;
  targetY: number;
  t: number;
  active: boolean;
}> = ({ targetX, targetY, t, active }) => {
  if (!active) return null;
  const step = Math.floor(t * 22);
  const s = (n: number) => Math.sin(step * 23.1 + n * 51.7);
  const pts = [
    [targetX + s(1) * 55, -30],
    [targetX + s(2) * 85, targetY * 0.25],
    [targetX + s(3) * 70, targetY * 0.52],
    [targetX + s(4) * 55, targetY * 0.78],
    [targetX, targetY],
  ];
  const d = pts.map((p, i) => `${i === 0 ? "M" : "L"} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
  return (
    <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <path d={d} fill="none" stroke="#38bdf8" strokeWidth={82} opacity={0.34} strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} fill="none" stroke="#7ce8ff" strokeWidth={42} opacity={0.72} strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} fill="none" stroke="#ffffff" strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" />
      <BoltPath seed={step + 3} x0={pts[1][0]} y0={pts[1][1]} x1={pts[1][0] - 190} y1={pts[2][1] + 90} spread={32} width={5} />
      <BoltPath seed={step + 9} x0={pts[2][0]} y0={pts[2][1]} x1={pts[2][0] + 210} y1={pts[3][1] + 60} spread={34} width={4.5} />
      <ellipse cx={targetX} cy={targetY} rx={190} ry={48} fill="#7ce8ff" opacity={0.55} />
      <ellipse cx={targetX} cy={targetY} rx={96} ry={22} fill="#ffffff" opacity={0.9} />
    </svg>
  );
};

export const ImpactRingSVG: React.FC<{
  cx: number;
  cy: number;
  elapsed: number;
  color?: string;
  dust?: boolean;
}> = ({ cx, cy, elapsed, color = "#67f3ff", dust = false }) => {
  if (elapsed <= 0 || elapsed > 0.9) return null;
  const r = 24 + elapsed * 640;
  const op = Math.max(0, 1 - elapsed / 0.36);

  return (
    <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      {op > 0.01 && (
        <>
          <circle cx={cx} cy={cy} r={r} fill="none" stroke={color} strokeWidth={22 * op} opacity={op} />
          <circle cx={cx} cy={cy} r={r * 0.65} fill="none" stroke="#ffffff" strokeWidth={9 * op} opacity={op} />
        </>
      )}
      {Array.from({ length: 14 }, (_, i) => {
        const a = (i / 14) * Math.PI * 2 + 0.25;
        const speed = 380 + (i % 3) * 110;
        const px = cx + Math.cos(a) * speed * elapsed;
        const py = cy + Math.sin(a) * speed * elapsed;
        const sop = Math.max(0, 1 - elapsed / 0.72);
        return dust ? (
          <circle key={i} cx={px} cy={py} r={14 + (i % 3) * 8} fill="#786b63" opacity={sop * 0.65} />
        ) : (
          <line
            key={i}
            x1={px - Math.cos(a) * 30}
            y1={py - Math.sin(a) * 30}
            x2={px}
            y2={py}
            stroke={i % 2 === 0 ? "#ffffff" : color}
            strokeWidth={6}
            strokeLinecap="round"
            opacity={sop}
          />
        );
      })}
    </svg>
  );
};

export const DustSkidSVG: React.FC<{ x: number; y: number; elapsed: number }> = ({ x, y, elapsed }) => (
  <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
    {Array.from({ length: 6 }, (_, i) => {
      const cx = x - 60 - i * 44;
      const cy = y - (i % 2) * 18 - elapsed * 25;
      const r = 34 + i * 10;
      return <circle key={i} cx={cx} cy={cy} r={r} fill="#a8988a" opacity={Math.max(0.15, 0.55 - i * 0.06)} />;
    })}
  </svg>
);
