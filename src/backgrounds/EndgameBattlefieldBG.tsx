import React from "react";
import { INK } from "../puppets/PuppetPrimitives";

export type BattlefieldMood = "battle" | "storm" | "crimson" | "warm";

export const EndgameBattlefieldBG: React.FC<{
  panX?: number;
  panY?: number;
  zoom?: number;
  mood?: BattlefieldMood;
  showArmy?: boolean;
  armyFrozen?: boolean;
  groundOnly?: boolean;
  t?: number;
}> = ({
  panX = 0,
  panY = 0,
  zoom = 1,
  mood = "battle",
  showArmy = false,
  armyFrozen = false,
  groundOnly = false,
  t = 0,
}) => {
  const skyPalette = {
    battle: ["#1e212b", "#453b3a", "#855e49", "#c98b5b"],
    storm: ["#101829", "#1f324d", "#345978", "#5ea3c4"],
    crimson: ["#1c1218", "#4d2324", "#9c3d2c", "#e87e48"],
    warm: ["#262229", "#5c4a3d", "#a67d53", "#f0cb8b"],
  }[mood];

  const fogFlash = mood === "storm" && ((t * 5) % 3) > 2.82 ? 0.25 : 0;

  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
      <svg
        width="1080"
        height="1920"
        viewBox="0 0 1080 1920"
        style={{
          position: "absolute",
          inset: 0,
          transform: `translate(${panX * 0.08}px, ${panY * 0.06}px) scale(${1 + (zoom - 1) * 0.14})`,
        }}
      >
        <defs>
          <linearGradient id={`egSky_${mood}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={skyPalette[0]} />
            <stop offset="38%" stopColor={skyPalette[1]} />
            <stop offset="72%" stopColor={skyPalette[2]} />
            <stop offset="100%" stopColor={skyPalette[3]} />
          </linearGradient>
        </defs>
        <rect width="1080" height="1920" fill={`url(#egSky_${mood})`} />
        <g fill={mood === "storm" ? "#101a2c" : "#2b2626"} opacity="0.58">
          <ellipse cx={210} cy={290} rx={300} ry={96} />
          <ellipse cx={830} cy={380} rx={320} ry={110} />
          <ellipse cx={540} cy={190} rx={380} ry={78} />
        </g>
        <circle
          cx={mood === "crimson" ? 780 : 260}
          cy={1020}
          r={240}
          fill={mood === "storm" ? "#7ce8ff" : "#ff9b42"}
          opacity={mood === "storm" ? 0.18 + fogFlash : 0.24}
        />
      </svg>

      {!groundOnly && (
        <svg
          width="1080"
          height="1920"
          viewBox="0 0 1080 1920"
          style={{
            position: "absolute",
            inset: 0,
            filter: "blur(2.2px)",
            transform: `translate(${panX * 0.28}px, ${panY * 0.16}px) scale(${1 + (zoom - 1) * 0.3})`,
          }}
        >
          <g fill="#2e2929" opacity="0.48">
            <ellipse cx={160} cy={780 - ((t * 26) % 70)} rx={85} ry={220} />
            <ellipse cx={910} cy={820 - ((t * 20) % 60)} rx={95} ry={240} />
          </g>
          <path
            d="M -60 1190 L 110 920 L 290 1060 L 490 880 L 690 1020 L 890 860 L 1140 1150 L 1140 1300 L -60 1300 Z"
            fill={mood === "storm" ? "#1c2838" : "#3a3130"}
            opacity="0.88"
          />
          <g fill={mood === "storm" ? "#243247" : "#4a3f3c"} stroke="#1d1818" strokeWidth={4}>
            <g transform="translate(220, 1080) rotate(-18)">
              <rect x={-70} y={-280} width={140} height={320} />
              <line x1={-40} y1={-280} x2={-40} y2={-350} stroke="#2a2424" strokeWidth={8} />
              <line x1={20} y1={-280} x2={40} y2={-370} stroke="#2a2424" strokeWidth={8} />
            </g>
            <g transform="translate(860, 1090) rotate(14)">
              <rect x={-64} y={-240} width={128} height={290} />
              <line x1={-28} y1={-240} x2={-50} y2={-320} stroke="#2a2424" strokeWidth={8} />
            </g>
          </g>

          {showArmy && (
            <g opacity={0.82}>
              <g fill="#2d2630">
                <rect x={715} y={760} width={68} height={155} rx={30} />
                <circle cx={749} cy={726} r={34} />
                <line x1={732} y1={905} x2={724} y2={1060} stroke="#2d2630" strokeWidth={24} strokeLinecap="round" />
                <line x1={766} y1={905} x2={774} y2={1060} stroke="#2d2630" strokeWidth={24} strokeLinecap="round" />
              </g>
              <g transform={`translate(285, ${armyFrozen ? 840 : 840 + Math.sin(t * 4) * 14})`}>
                <rect x={-16} y={-28} width={32} height={46} rx={14} fill="#3d1e22" />
                <circle cx={0} cy={-44} r={18} fill="#3d1e22" />
                <circle cx={0} cy={-10} r={6} fill="#7ce8ff" />
              </g>
              {[90, 145, 200, 360, 420, 620, 680, 845, 920, 985].map((ax, i) => (
                <g key={i} transform={`translate(${ax}, 1110)`} fill="#252126">
                  <rect x={-12} y={-56} width={24} height={44} rx={10} />
                  <circle cx={0} cy={-70} r={14} />
                  {i % 2 === 0 && <line x1={14} y1={-88} x2={14} y2={0} stroke="#3f3a40" strokeWidth={4} />}
                  {i === 3 && <circle cx={0} cy={-42} r={22} fill="#ef4444" opacity={0.42} />}
                </g>
              ))}
            </g>
          )}
        </svg>
      )}

      {!groundOnly && (
        <svg
          width="1080"
          height="1920"
          viewBox="0 0 1080 1920"
          style={{
            position: "absolute",
            inset: 0,
            transform: `translate(${panX * 0.56}px, ${panY * 0.36}px) scale(${1 + (zoom - 1) * 0.58})`,
          }}
        >
          <polygon points="-40,1190 140,1110 245,1155 180,1220 -40,1240" fill="#544b45" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <line x1={115} y1={1124} x2={98} y2={1048} stroke="#2b2726" strokeWidth={7} strokeLinecap="round" />
          <line x1={145} y1={1114} x2={172} y2={1042} stroke="#2b2726" strokeWidth={6} strokeLinecap="round" />
          <polygon points="880,1165 995,1095 1130,1135 1130,1240 855,1225" fill="#4f4641" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <line x1={965} y1={1115} x2={942} y2={1035} stroke="#2b2726" strokeWidth={7} strokeLinecap="round" />
        </svg>
      )}

      <svg
        width="1080"
        height="1920"
        viewBox="0 0 1080 1920"
        style={{
          position: "absolute",
          inset: 0,
          transform: `translate(${panX * 0.9}px, ${panY * 0.72}px) scale(${1 + (zoom - 1) * 0.85})`,
        }}
      >
        <defs>
          <linearGradient id="egGround" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#635348" />
            <stop offset="45%" stopColor="#4a3e36" />
            <stop offset="100%" stopColor="#26201c" />
          </linearGradient>
        </defs>
        <rect x={-120} y={groundOnly ? 920 : 1175} width={1320} height={1060} fill="url(#egGround)" stroke={INK} strokeWidth={4} />
        <ellipse cx={290} cy={groundOnly ? 1310 : 1410} rx={120} ry={22} fill={mood === "storm" ? "#3b6d8a" : "#3a3634"} opacity={0.48} />
        <ellipse cx={810} cy={groundOnly ? 1380 : 1465} rx={140} ry={24} fill={mood === "storm" ? "#3b6d8a" : "#3a3634"} opacity={0.45} />

        {Array.from({ length: 18 }, (_, i) => {
          const rx = ((i * 217 + 35) % 1020) + 30;
          const ry = (groundOnly ? 1080 : 1225) + ((i * 97) % 490);
          const s = 0.65 + (i % 4) * 0.28;
          return (
            <polygon
              key={i}
              points={`${rx - 22 * s},${ry} ${rx - 10 * s},${ry - 16 * s} ${rx + 18 * s},${ry - 12 * s} ${rx + 28 * s},${ry + 6 * s} ${rx - 14 * s},${ry + 12 * s}`}
              fill={i % 2 === 0 ? "#524944" : "#3b3532"}
              stroke={INK}
              strokeWidth={3.8}
            />
          );
        })}
      </svg>

      <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        {Array.from({ length: 22 }, (_, i) => {
          const px = (i * 149 + t * (24 + (i % 3) * 14)) % 1080;
          const py = 160 + ((i * 233) % 1350) + Math.sin(t * 1.8 + i) * 16;
          const isEmber = i % 3 === 0;
          return (
            <circle
              key={i}
              cx={px}
              cy={py}
              r={isEmber ? 3.5 + (i % 2) * 1.5 : 2.8}
              fill={mood === "storm" && isEmber ? "#7ce8ff" : isEmber ? "#ff9f43" : "#cbd5e1"}
              opacity={isEmber ? 0.72 : 0.35}
            />
          );
        })}
        {fogFlash > 0 && <rect width="1080" height="1920" fill="#bceeff" opacity={fogFlash} />}
      </svg>
    </div>
  );
};
