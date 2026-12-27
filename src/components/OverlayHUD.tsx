import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import syncData from "../data/sync.json";

const { fontFamily } = loadFont("normal", {
  weights: ["700", "900"],
  subsets: ["latin"],
});

const MinuteBanner: React.FC<{
  t: number;
  start: number;
  end: number;
  label: string;
  accent?: string;
}> = ({ t, start, end, label, accent = "#e8c058" }) => {
  const op = Math.min(
    interpolate(t, [start, start + 0.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    interpolate(t, [end - 0.25, end], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
  );
  if (op <= 0.01) return null;
  const dy = interpolate(t, [start, start + 0.22], [-18, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        top: 196,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        gap: 16,
        opacity: op,
        transform: `translateY(${dy}px)`,
      }}
    >
      <div style={{ width: 92, height: 3.5, background: `linear-gradient(90deg, transparent, ${accent})` }} />
      <div
        style={{
          background: "rgba(13, 17, 26, 0.92)",
          border: `3px solid ${accent}`,
          padding: "12px 42px",
          clipPath: "polygon(16px 0, calc(100% - 16px) 0, 100% 50%, calc(100% - 16px) 100%, 16px 100%, 0 50%)",
          boxShadow: "0 10px 28px rgba(0,0,0,0.58)",
        }}
      >
        <span
          style={{
            color: "#ffffff",
            fontSize: 42,
            fontWeight: 900,
            letterSpacing: "0.14em",
            textTransform: "uppercase",
          }}
        >
          {label}
        </span>
      </div>
      <div style={{ width: 92, height: 3.5, background: `linear-gradient(270deg, transparent, ${accent})` }} />
    </div>
  );
};

export const OverlayHUD: React.FC<{ t: number }> = ({ t }) => {
  const { shots, subtitles } = syncData;
  const activeSub = subtitles.find((sub) => t >= sub.start && t <= sub.end);

  const egOp = Math.min(
    interpolate(t, [0.15, 0.42], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    interpolate(t, [shots.s02_min1_charge - 0.3, shots.s02_min1_charge], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );

  return (
    <AbsoluteFill style={{ pointerEvents: "none", fontFamily }}>
      {egOp > 0.01 && (
        <div
          style={{
            position: "absolute",
            top: 148,
            left: 68,
            opacity: egOp,
            color: "#ffffff",
            textShadow: "0 3px 14px rgba(0,0,0,0.68)",
          }}
        >
          <div style={{ fontSize: 26, fontWeight: 700, letterSpacing: "0.18em", opacity: 0.9 }}>ENDGAME</div>
          <div style={{ fontSize: 50, fontWeight: 900, letterSpacing: "0.06em" }}>FINAL BATTLE</div>
        </div>
      )}

      <MinuteBanner t={t} start={shots.s02_min1_charge + 0.04} end={shots.s02_min1_charge + 2.1} label="MINUTE 1" accent="#e8c058" />
      <MinuteBanner t={t} start={shots.s07_min2_lightning + 0.04} end={shots.s07_min2_lightning + 2.0} label="MINUTE 2" accent="#38e8ff" />
      <MinuteBanner t={t} start={shots.s11_min3_thor_smile + 0.04} end={shots.s11_min3_thor_smile + 2.0} label="MINUTE 3" accent="#e8c058" />
      <MinuteBanner t={t} start={shots.s13_min4_sword + 0.04} end={shots.s13_min4_sword + 2.0} label="MINUTE 4" accent="#f87171" />

      {activeSub && (
        <div
          style={{
            position: "absolute",
            top: "73.2%",
            left: 52,
            right: 52,
            display: "flex",
            justifyContent: "center",
            textAlign: "center",
          }}
        >
          <span
            style={{
              color: "#ffffff",
              fontSize: 70,
              fontWeight: 900,
              lineHeight: 1.08,
              letterSpacing: "-0.015em",
              WebkitTextStroke: "15px #07080c",
              paintOrder: "stroke fill",
              filter: "drop-shadow(0px 6px 12px rgba(0,0,0,0.78))",
            }}
          >
            {activeSub.text}
          </span>
        </div>
      )}
    </AbsoluteFill>
  );
};
