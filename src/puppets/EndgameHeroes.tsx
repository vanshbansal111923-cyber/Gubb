import React, { useId } from "react";
import {
  INK,
  BasePuppetProps,
  PuppetArm,
  PuppetLegs,
  PuppetFace,
  PuppetStageWrap,
  BoltPath,
} from "./PuppetPrimitives";

const cleanId = (raw: string) => raw.replace(/[^a-zA-Z0-9_-]/g, "");

const CylShadeDef: React.FC<{ id: string; darkAlpha?: number }> = ({ id, darkAlpha = 0.28 }) => (
  <linearGradient id={id} x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stopColor="#ffffff" stopOpacity={0.14} />
    <stop offset="32%" stopColor="#ffffff" stopOpacity={0.0} />
    <stop offset="68%" stopColor="#090a12" stopOpacity={0.02} />
    <stop offset="100%" stopColor="#090a12" stopOpacity={darkAlpha} />
  </linearGradient>
);

export const MjolnirArt: React.FC<{
  lightning?: boolean;
  t?: number;
  scale?: number;
  angle?: number;
  x?: number;
  y?: number;
}> = ({ lightning = false, t = 0, scale = 1, angle = 0, x = 0, y = 0 }) => {
  const step = Math.floor(t * 22);
  return (
    <g transform={`translate(${x}, ${y}) rotate(${angle}) scale(${scale})`}>
      <path d="M 0 38 C -14 68, 18 76, 4 38" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" />
      <path d="M 0 38 C -14 68, 18 76, 4 38" fill="none" stroke="#8a5430" strokeWidth={3.5} strokeLinecap="round" />
      <line x1={0} y1={38} x2={0} y2={-66} stroke={INK} strokeWidth={24} strokeLinecap="round" />
      <line x1={0} y1={38} x2={0} y2={-66} stroke="#784626" strokeWidth={13} strokeLinecap="round" />
      {[-34, -18, -2, 14].map((gy) => (
        <line key={gy} x1={-7} y1={gy} x2={7} y2={gy + 4} stroke="#4a2a14" strokeWidth={3.5} />
      ))}
      <circle cx={0} cy={40} r={9.5} fill="#cbd5e1" stroke={INK} strokeWidth={5} />

      <g transform="translate(0, -86)">
        {lightning && (
          <rect x={-64} y={-40} width={128} height={80} rx={18} fill="#38bdf8" opacity={0.26} />
        )}
        <polygon
          points="-44,-30 44,-30 56,-20 56,20 44,30 -44,30 -56,20 -56,-20"
          fill="#94a3b8"
          stroke={INK}
          strokeWidth={9}
          strokeLinejoin="round"
        />
        <polygon points="-42,-27 42,-27 50,-19 -50,-19" fill="#e2e8f0" />
        <polygon points="-42,27 42,27 50,19 -50,19" fill="#64748b" />
        <rect
          x={-36}
          y={-14}
          width={72}
          height={28}
          rx={4}
          fill="none"
          stroke={lightning ? "#7ceeff" : "#475569"}
          strokeWidth={3.5}
        />
        <polygon
          points="0,-10 10,0 0,10 -10,0"
          fill={lightning ? "#e0fcff" : "#cbd5e1"}
          stroke={lightning ? "#22d3ee" : "#475569"}
          strokeWidth={2.5}
        />
        {lightning && (
          <g>
            <BoltPath seed={step + 2} x0={-58} y0={-24} x1={28} y1={-34} spread={12} />
            <BoltPath seed={step + 6} x0={56} y0={-18} x1={52} y1={28} spread={11} />
            <BoltPath seed={step + 10} x0={-54} y0={22} x1={38} y1={32} spread={11} />
            <BoltPath seed={step + 14} x0={-48} y0={-4} x1={48} y1={4} spread={10} />
          </g>
        )}
      </g>
    </g>
  );
};

export const DoubleBladeSwordArt: React.FC<{
  scale?: number;
  angle?: number;
  x?: number;
  y?: number;
}> = ({ scale = 1, angle = 0, x = 0, y = 0 }) => (
  <g transform={`translate(${x}, ${y}) rotate(${angle}) scale(${scale})`}>
    <polygon points="-14,-30 14,-30 18,-156 0,-212 -18,-156" fill="#64748b" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    <polygon points="0,-32 12,-32 15,-154 0,-206" fill="#cbd5e1" />
    <polygon points="-14,30 14,30 18,156 0,212 -18,156" fill="#64748b" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    <polygon points="0,32 12,32 15,154 0,206" fill="#cbd5e1" />
    <rect x={-16} y={-32} width={32} height={64} rx={6} fill="#3d2c20" stroke={INK} strokeWidth={7} />
    <rect x={-22} y={-34} width={44} height={12} rx={4} fill="#eab942" stroke={INK} strokeWidth={5} />
    <rect x={-22} y={22} width={44} height={12} rx={4} fill="#eab942" stroke={INK} strokeWidth={5} />
  </g>
);

export const VibraniumShieldArt: React.FC<{
  scale?: number;
  angle?: number;
  x?: number;
  y?: number;
  lightning?: boolean;
  t?: number;
}> = ({ scale = 1, angle = 0, x = 0, y = 0, lightning = false, t = 0 }) => {
  const step = Math.floor(t * 24);
  return (
    <g transform={`translate(${x}, ${y}) rotate(${angle}) scale(${scale})`}>
      {lightning && <circle cx={0} cy={0} r={88} fill="#38bdf8" opacity={0.32} />}
      <circle cx={0} cy={0} r={68} fill="#c81e24" stroke={INK} strokeWidth={9} />
      <circle cx={0} cy={0} r={51} fill="#f1f5f9" stroke={INK} strokeWidth={5} />
      <circle cx={0} cy={0} r={36} fill="#c81e24" stroke={INK} strokeWidth={5} />
      <circle cx={0} cy={0} r={22} fill="#1e40af" stroke={INK} strokeWidth={4.5} />
      <polygon
        points="0,-18 4.8,-5.5 18,-5.5 7.2,2.8 11,15.5 0,7.8 -11,15.5 -7.2,2.8 -18,-5.5 -4.8,-5.5"
        fill="#f8fafc"
      />
      <path d="M -38 -42 A 54 54 0 0 1 36 -44" fill="none" stroke="#ffffff" strokeWidth={7} opacity={0.32} strokeLinecap="round" />
      {lightning && (
        <g>
          <BoltPath seed={step + 3} x0={-66} y0={-22} x1={62} y1={-34} spread={18} width={3.2} />
          <BoltPath seed={step + 7} x0={-52} y0={42} x1={58} y1={28} spread={16} width={2.8} />
          <BoltPath seed={step + 11} x0={-12} y0={-66} x1={18} y1={66} spread={15} width={2.6} />
        </g>
      )}
    </g>
  );
};

export const StormbreakerArt: React.FC<{
  scale?: number;
  angle?: number;
  x?: number;
  y?: number;
}> = ({ scale = 1, angle = 0, x = 0, y = 0 }) => (
  <g transform={`translate(${x}, ${y}) rotate(${angle}) scale(${scale})`}>
    <path d="M -6 56 C -10 18, 4 -34, -2 -118 C -4 -138, 2 -156, 8 -164" fill="none" stroke={INK} strokeWidth={22} strokeLinecap="round" />
    <path d="M -6 56 C -10 18, 4 -34, -2 -118 C -4 -138, 2 -156, 8 -164" fill="none" stroke="#7a4626" strokeWidth={11} strokeLinecap="round" />
    <g transform="translate(2, -122) rotate(12)">
      <path d="M -16 -24 L -56 -28 L -64 -18 L -64 18 L -56 28 L -16 24 L 18 28 L 58 62 C 74 30, 74 -30, 58 -62 L 18 -28 Z" fill="#708094" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      <path d="M 16 -24 L 54 -56 C 64 -26, 64 26, 54 56 L 16 24 Z" fill="#9fb0c4" />
      <path d="M 55 -56 C 68 -24, 68 24, 55 56" fill="none" stroke="#dff6ff" strokeWidth={6} strokeLinecap="round" />
      <path d="M -22 -24 L 22 24 M 20 -24 L -20 24" stroke={INK} strokeWidth={13} strokeLinecap="round" />
      <path d="M -22 -24 L 22 24 M 20 -24 L -20 24" stroke="#8f542e" strokeWidth={6} strokeLinecap="round" />
    </g>
  </g>
);

export type SpideyEyeMode = "normal" | "happy" | "wide" | "narrow" | "electric";

export const IronSpiderPuppet: React.FC<
  BasePuppetProps & {
    eyeMode?: SpideyEyeMode;
    holdMjolnir?: boolean;
    mjolnirAngle?: number;
    mjolnirHand?: "left" | "right";
    lightningAura?: boolean;
    t?: number;
  }
> = (props) => {
  const {
    headTilt = 0,
    eyeShiftX = 0,
    leftUpper = 28,
    leftElbow = -30,
    rightUpper = -28,
    rightElbow = 30,
    leftHand = "fist",
    rightHand = "fist",
    eyeMode = "normal",
    holdMjolnir = false,
    mjolnirAngle = 15,
    mjolnirHand = "right",
    lightningAura = false,
    t = 0,
  } = props;
  const uid = cleanId(useId());
  const step = Math.floor(t * 20);
  const lensFill = eyeMode === "electric" ? "#e0fcff" : "#ffffff";

  return (
    <PuppetStageWrap props={props} shadowRx={76}>
      <defs>
        <CylShadeDef id={`${uid}_cyl`} darkAlpha={0.28} />
        <clipPath id={`${uid}_head`}>
          <ellipse cx={200} cy={192} rx={104} ry={98} />
        </clipPath>
        <clipPath id={`${uid}_torso`}>
          <rect x={136} y={272} width={128} height={204} rx={58} />
        </clipPath>
      </defs>

      {lightningAura && (
        <ellipse cx={200} cy={310} rx={152} ry={225} fill="#38bdf8" opacity={0.18 + Math.sin(t * 18) * 0.04} />
      )}

      <g fill="none" strokeLinecap="round" strokeLinejoin="round">
        {[
          "M 164 316 L 102 246 L 62 126",
          "M 236 316 L 298 246 L 338 126",
          "M 158 352 L 74 304 L 32 216",
          "M 242 352 L 326 304 L 368 216",
        ].map((d, i) => (
          <g key={i}>
            <path d={d} stroke={INK} strokeWidth={22} />
            <path d={d} stroke="#eab942" strokeWidth={11} />
            <path d={d} stroke="#fef08a" strokeWidth={3} opacity={0.62} />
          </g>
        ))}
      </g>

      <PuppetLegs lx={172} rx={228} topY={466} footY={588} bootColor="#c81e24" />

      <PuppetArm
        sx={142}
        sy={322}
        upperAngle={leftUpper}
        elbowAngle={leftElbow}
        upperLen={54}
        foreLen={48}
        thickness={19}
        sleeveColor="#1d356b"
        skinColor="#d42026"
        cuffColor="#d42026"
        handStyle={leftHand}
        handContent={
          holdMjolnir && mjolnirHand === "left" ? (
            <MjolnirArt lightning={lightningAura} t={t} angle={mjolnirAngle} scale={1.0} />
          ) : undefined
        }
      />

      <rect x={136} y={272} width={128} height={204} rx={58} fill="#1d356b" stroke={INK} strokeWidth={10.5} />
      <g clipPath={`url(#${uid}_torso)`}>
        <path d="M 126 266 L 274 266 L 250 388 L 200 448 L 150 388 Z" fill="#d42026" stroke={INK} strokeWidth={7} />
        <path d="M 148 386 L 200 446 L 252 386" fill="none" stroke="#f0c84e" strokeWidth={5.5} />
        <ellipse cx={200} cy={352} rx={12} ry={18} fill="#f5d056" stroke={INK} strokeWidth={3.5} />
        <circle cx={200} cy={330} r={7.5} fill="#f5d056" stroke={INK} strokeWidth={3} />
        <g stroke="#f5d056" strokeWidth={4.5} strokeLinecap="round" fill="none">
          <path d="M 188 340 L 164 316 M 188 348 L 160 338 M 188 358 L 162 374 M 188 366 L 166 392" />
          <path d="M 212 340 L 236 316 M 212 348 L 240 338 M 212 358 L 238 374 M 212 366 L 234 392" />
        </g>
        <rect x={136} y={272} width={128} height={204} fill={`url(#${uid}_cyl)`} />
      </g>
      <rect x={136} y={272} width={128} height={204} rx={58} fill="none" stroke={INK} strokeWidth={10.5} />

      <g transform={`translate(200, 272) rotate(${headTilt}) translate(-200, -272)`}>
        <ellipse cx={200} cy={192} rx={104} ry={98} fill="#d42026" stroke={INK} strokeWidth={11} />
        <g clipPath={`url(#${uid}_head)`}>
          <g stroke="rgba(18,19,24,0.68)" strokeWidth={3.5} fill="none">
            {[0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330].map((deg) => {
              const r = (deg * Math.PI) / 180;
              return <line key={deg} x1={200} y1={212} x2={200 + Math.cos(r) * 140} y2={212 + Math.sin(r) * 140} />;
            })}
            {[34, 64, 94].map((rad) => (
              <circle key={rad} cx={200} cy={212} r={rad} />
            ))}
          </g>
          <ellipse cx={200} cy={192} rx={104} ry={98} fill={`url(#${uid}_cyl)`} />
        </g>
        <ellipse cx={200} cy={192} rx={104} ry={98} fill="none" stroke={INK} strokeWidth={10.5} />

        <g transform={`translate(${Math.max(-10, Math.min(10, eyeShiftX * 1.4))}, 0)`}>
          {[-1, 1].map((side) => (
            <g key={side} transform={`translate(200, 198) scale(${side}, 1)`}>
              {eyeMode === "electric" && (
                <path d="M 14 14 C 24 -36, 72 -40, 88 -18 C 76 22, 34 26, 14 14 Z" fill="#38bdf8" opacity={0.5} />
              )}
              <path
                d={
                  eyeMode === "happy"
                    ? "M 14 10 C 30 -32, 68 -36, 86 -16 C 72 18, 38 22, 14 10 Z"
                    : eyeMode === "wide"
                    ? "M 10 22 C 18 -46, 74 -52, 92 -20 C 84 34, 30 42, 10 22 Z"
                    : eyeMode === "narrow" || eyeMode === "electric"
                    ? "M 14 8 C 32 -22, 72 -28, 88 -14 C 74 16, 36 20, 14 8 Z"
                    : "M 12 18 C 22 -42, 70 -48, 88 -22 C 80 30, 34 38, 12 18 Z"
                }
                fill={lensFill}
                stroke={eyeMode === "electric" ? "#0891b2" : INK}
                strokeWidth={11}
                strokeLinejoin="round"
              />
            </g>
          ))}
        </g>
      </g>

      <PuppetArm
        sx={258}
        sy={322}
        upperAngle={rightUpper}
        elbowAngle={rightElbow}
        upperLen={54}
        foreLen={48}
        thickness={19}
        sleeveColor="#1d356b"
        skinColor="#d42026"
        cuffColor="#d42026"
        handStyle={rightHand}
        handContent={
          holdMjolnir && mjolnirHand === "right" ? (
            <MjolnirArt lightning={lightningAura} t={t} angle={mjolnirAngle} scale={1.0} />
          ) : undefined
        }
      />

      {lightningAura && (
        <g>
          <BoltPath seed={step + 1} x0={118} y0={282} x1={68} y1={146} spread={14} width={2.4} />
          <BoltPath seed={step + 4} x0={282} y0={282} x1={332} y1={146} spread={14} width={2.4} />
          <BoltPath seed={step + 8} x0={138} y0={350} x1={262} y1={320} spread={16} width={2.4} />
          <BoltPath seed={step + 12} x0={150} y0={420} x1={250} y1={452} spread={15} width={2.4} />
          <BoltPath seed={step + 16} x0={108} y0={152} x1={164} y1={94} spread={12} width={2.2} />
        </g>
      )}
    </PuppetStageWrap>
  );
};

export const ThorEndgamePuppet: React.FC<
  BasePuppetProps & {
    showStormbreaker?: boolean;
    axeAngle?: number;
    kneeling?: boolean;
  }
> = (props) => {
  const {
    headTilt = 0,
    eyeShiftX = 0,
    leftUpper = 22,
    leftElbow = -18,
    rightUpper = -22,
    rightElbow = 18,
    leftHand = "relax",
    rightHand = "fist",
    expr = "determined",
    rimColor = "#ffe8ad",
    rimOpacity = 0.48,
    showStormbreaker = false,
    axeAngle = 15,
    kneeling = false,
  } = props;
  const uid = cleanId(useId());

  return (
    <PuppetStageWrap props={props} shadowRx={kneeling ? 92 : 84}>
      <defs>
        <CylShadeDef id={`${uid}_cyl`} darkAlpha={0.3} />
        <clipPath id={`${uid}_head`}>
          <ellipse cx={200} cy={196} rx={108} ry={96} />
        </clipPath>
        <clipPath id={`${uid}_torso`}>
          <rect x={124} y={272} width={152} height={208} rx={68} />
        </clipPath>
      </defs>

      <path d="M 128 294 L 272 294 C 288 370, 300 440, 290 504 Q 200 528, 110 504 C 100 440, 112 370, 128 294 Z" fill="#a81d25" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
      <path d="M 102 200 C 88 265, 96 340, 124 360 L 276 360 C 304 340, 312 265, 298 200 Z" fill="#d9b252" stroke={INK} strokeWidth={9} />

      {kneeling ? (
        <g stroke={INK} strokeWidth={16} strokeLinecap="round" strokeLinejoin="round" fill="none">
          <path d="M 164 468 L 136 544 L 188 570" />
          <path d="M 236 468 L 260 554 L 208 570" />
        </g>
      ) : (
        <PuppetLegs lx={168} rx={232} topY={466} footY={588} strokeWidth={15} />
      )}

      <PuppetArm
        sx={130}
        sy={322}
        upperAngle={leftUpper}
        elbowAngle={leftElbow}
        upperLen={56}
        foreLen={50}
        thickness={22}
        sleeveColor="#222940"
        skinColor="#f2d5ba"
        cuffColor="#94a3b8"
        handStyle={leftHand}
      />

      <rect x={124} y={272} width={152} height={208} rx={68} fill="#1f2538" stroke={INK} strokeWidth={11} />
      <g clipPath={`url(#${uid}_torso)`}>
        <path d="M 134 316 Q 200 338, 266 316" fill="none" stroke="#36405c" strokeWidth={5} />
        <rect x={118} y={422} width={164} height={22} fill="#332620" stroke={INK} strokeWidth={5} />
        <rect x={182} y={424} width={36} height={18} rx={4} fill="#94a3b8" stroke={INK} strokeWidth={4} />
        <path d="M 130 300 Q 128 380, 146 456" fill="none" stroke={rimColor} strokeWidth={9} opacity={rimOpacity * 0.55} />
        <rect x={124} y={272} width={152} height={208} fill={`url(#${uid}_cyl)`} />
      </g>
      <rect x={124} y={272} width={152} height={208} rx={68} fill="none" stroke={INK} strokeWidth={10.5} />

      {[
        [168, 326], [232, 326],
        [166, 368], [234, 368],
        [170, 408], [230, 408],
      ].map(([dx, dy], idx) => (
        <g key={idx}>
          <circle cx={dx} cy={dy} r={11.5} fill="#cbd5e1" stroke={INK} strokeWidth={4.5} />
          <circle cx={dx - 2.5} cy={dy - 2.5} r={3.5} fill="#ffffff" />
        </g>
      ))}

      <g transform={`translate(200, 272) rotate(${headTilt}) translate(-200, -272)`}>
        <ellipse cx={200} cy={196} rx={108} ry={96} fill="#f4d6bc" stroke={INK} strokeWidth={11} />
        <g clipPath={`url(#${uid}_head)`}>
          <path d="M 96 206 C 98 298, 302 298, 304 206 C 280 232, 242 238, 200 236 C 158 238, 120 232, 96 206 Z" fill="#cfa247" stroke={INK} strokeWidth={6} />
          <path d="M 86 226 C 80 116, 146 84, 204 84 C 272 84, 322 124, 314 222 C 296 184, 270 152, 232 136 C 196 154, 152 152, 122 146 C 106 168, 96 196, 86 226 Z" fill="#e5c565" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
          <ellipse cx={200} cy={196} rx={108} ry={96} fill={`url(#${uid}_cyl)`} />
        </g>
        <ellipse cx={200} cy={196} rx={108} ry={96} fill="none" stroke={INK} strokeWidth={10.5} />

        {[178, 222].map((bx, i) => (
          <g key={i}>
            <path d={`M ${bx - 10} 274 Q ${bx} 312, ${bx} 326 Q ${bx} 312, ${bx + 10} 274 Z`} fill="#cfa247" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
            <rect x={bx - 8} y={294} width={16} height={7} rx={2} fill="#f0c84e" stroke={INK} strokeWidth={2.8} />
          </g>
        ))}

        <ellipse cx={200} cy={252} rx={36} ry={16} fill="#f4d6bc" />
        <PuppetFace cx={200} cy={202} expr={expr} eyeSpacing={40} eyeShiftX={eyeShiftX} browColor="#6b4d22" mouthYOffset={50} />
      </g>

      <PuppetArm
        sx={270}
        sy={322}
        upperAngle={rightUpper}
        elbowAngle={rightElbow}
        upperLen={56}
        foreLen={50}
        thickness={22}
        sleeveColor="#222940"
        skinColor="#f2d5ba"
        cuffColor="#94a3b8"
        handStyle={rightHand}
        handContent={showStormbreaker ? <StormbreakerArt angle={axeAngle} scale={0.96} /> : undefined}
      />
    </PuppetStageWrap>
  );
};

export const ThanosArmoredPuppet: React.FC<
  BasePuppetProps & {
    showSword?: boolean;
    swordAngle?: number;
  }
> = (props) => {
  const {
    headTilt = 0,
    eyeShiftX = 0,
    leftUpper = 24,
    leftElbow = -22,
    rightUpper = -30,
    rightElbow = -38,
    leftHand = "fist",
    rightHand = "fist",
    expr = "determined",
    rimColor = "#ffc480",
    rimOpacity = 0.5,
    showSword = true,
    swordAngle = 15,
  } = props;
  const uid = cleanId(useId());

  return (
    <PuppetStageWrap props={props} shadowRx={100}>
      <defs>
        <CylShadeDef id={`${uid}_cyl`} darkAlpha={0.34} />
        <clipPath id={`${uid}_head`}>
          <ellipse cx={200} cy={186} rx={124} ry={108} />
        </clipPath>
        <clipPath id={`${uid}_torso`}>
          <rect x={112} y={266} width={176} height={218} rx={72} />
        </clipPath>
      </defs>

      <PuppetLegs lx={162} rx={238} topY={472} footY={588} strokeWidth={19} bootColor="#c99b2a" />

      <PuppetArm
        sx={120}
        sy={320}
        upperAngle={leftUpper}
        elbowAngle={leftElbow}
        upperLen={62}
        foreLen={56}
        thickness={28}
        sleeveColor="#d9ad3b"
        skinColor="#864aa8"
        cuffColor="#e5be48"
        handStyle={leftHand}
      />

      <rect x={112} y={266} width={176} height={218} rx={72} fill="#26204a" stroke={INK} strokeWidth={11} />
      <g clipPath={`url(#${uid}_torso)`}>
        <rect x={106} y={264} width={188} height={116} fill="#dfb542" stroke={INK} strokeWidth={9} />
        <polygon points="160,264 240,264 200,342" fill="#26204a" stroke={INK} strokeWidth={8} />
        <line x1={200} y1={342} x2={200} y2={380} stroke={INK} strokeWidth={7} />
        <rect x={106} y={404} width={188} height={36} fill="#dfb542" stroke={INK} strokeWidth={8} />
        <rect x={174} y={406} width={52} height={32} rx={6} fill="#fae07a" stroke={INK} strokeWidth={6} />
        <rect x={112} y={266} width={176} height={218} fill={`url(#${uid}_cyl)`} />
      </g>
      <rect x={112} y={266} width={176} height={218} rx={72} fill="none" stroke={INK} strokeWidth={11} />

      <g transform={`translate(200, 268) rotate(${headTilt}) translate(-200, -268)`}>
        <ellipse cx={200} cy={186} rx={124} ry={108} fill="#8c50ad" stroke={INK} strokeWidth={11.5} />
        <g clipPath={`url(#${uid}_head)`}>
          <path d="M 68 156 Q 200 132, 332 156 L 332 62 L 68 62 Z" fill="#e5bd45" stroke={INK} strokeWidth={10} />
          <polygon points="184,74 216,74 210,164 190,164" fill="#fae07a" stroke={INK} strokeWidth={7} />
          <polygon points="74,152 104,156 108,242 74,230" fill="#c99b2a" stroke={INK} strokeWidth={7} />
          <polygon points="326,152 296,156 292,242 326,230" fill="#c99b2a" stroke={INK} strokeWidth={7} />
          <path d="M 88 214 C 82 128, 134 86, 200 84" fill="none" stroke={rimColor} strokeWidth={6} opacity={rimOpacity * 0.5} />
          <ellipse cx={200} cy={186} rx={124} ry={108} fill={`url(#${uid}_cyl)`} />
        </g>
        <ellipse cx={200} cy={186} rx={124} ry={108} fill="none" stroke={INK} strokeWidth={11} />

        {[184, 194, 206, 216].map((cx) => (
          <line key={cx} x1={cx} y1={256} x2={cx} y2={286} stroke="#36164c" strokeWidth={4.5} strokeLinecap="round" />
        ))}

        <PuppetFace cx={200} cy={196} expr={expr} eyeSpacing={46} eyeShiftX={eyeShiftX} browColor="#2d123e" mouthYOffset={44} />
      </g>

      <PuppetArm
        sx={280}
        sy={320}
        upperAngle={rightUpper}
        elbowAngle={rightElbow}
        upperLen={62}
        foreLen={56}
        thickness={28}
        sleeveColor="#d9ad3b"
        skinColor="#864aa8"
        cuffColor="#e5be48"
        handStyle={rightHand}
        handContent={showSword ? <DoubleBladeSwordArt scale={1.06} angle={swordAngle} /> : undefined}
      />
    </PuppetStageWrap>
  );
};

export const CapEndgamePuppet: React.FC<
  BasePuppetProps & {
    showShield?: boolean;
    shieldLightning?: boolean;
    shieldHand?: "left" | "right";
    t?: number;
  }
> = (props) => {
  const {
    headTilt = 0,
    eyeShiftX = 0,
    leftUpper = 24,
    leftElbow = -26,
    rightUpper = -22,
    rightElbow = 20,
    leftHand = "fist",
    rightHand = "fist",
    expr = "determined",
    showShield = true,
    shieldLightning = false,
    shieldHand = "left",
    t = 0,
  } = props;
  const uid = cleanId(useId());

  return (
    <PuppetStageWrap props={props} shadowRx={78}>
      <defs>
        <CylShadeDef id={`${uid}_cyl`} darkAlpha={0.28} />
        <clipPath id={`${uid}_head`}>
          <ellipse cx={200} cy={196} rx={104} ry={96} />
        </clipPath>
        <clipPath id={`${uid}_torso`}>
          <rect x={134} y={272} width={132} height={206} rx={60} />
        </clipPath>
      </defs>

      <PuppetLegs lx={170} rx={230} topY={468} footY={588} bootColor="#6b3d22" />

      <PuppetArm
        sx={138}
        sy={322}
        upperAngle={leftUpper}
        elbowAngle={leftElbow}
        upperLen={54}
        foreLen={48}
        thickness={20}
        sleeveColor="#1d407a"
        skinColor="#6b3d22"
        cuffColor="#6b3d22"
        handStyle={leftHand}
        handContent={
          showShield && shieldHand === "left" ? (
            <VibraniumShieldArt scale={1.1} lightning={shieldLightning} t={t} />
          ) : undefined
        }
      />

      <rect x={134} y={272} width={132} height={206} rx={60} fill="#1d407a" stroke={INK} strokeWidth={10.5} />
      <g clipPath={`url(#${uid}_torso)`}>
        {[148, 174, 200, 226].map((sx, idx) => (
          <rect key={sx} x={sx} y={388} width={26} height={54} fill={idx % 2 === 0 ? "#c81e24" : "#f1f5f9"} />
        ))}
        <rect x={156} y={270} width={14} height={154} fill="#5c3620" stroke={INK} strokeWidth={3.5} />
        <rect x={230} y={270} width={14} height={154} fill="#5c3620" stroke={INK} strokeWidth={3.5} />
        <rect x={128} y={422} width={144} height={24} fill="#5c3620" stroke={INK} strokeWidth={5} />
        <rect x={134} y={272} width={132} height={206} fill={`url(#${uid}_cyl)`} />
      </g>
      <rect x={134} y={272} width={132} height={206} rx={60} fill="none" stroke={INK} strokeWidth={10.5} />

      <polygon
        points="200,308 207,328 228,328 211,341 218,361 200,349 182,361 189,341 172,328 193,328"
        fill="#f8fafc"
        stroke={INK}
        strokeWidth={3.5}
      />

      <g transform={`translate(200, 272) rotate(${headTilt}) translate(-200, -272)`}>
        <ellipse cx={200} cy={196} rx={104} ry={96} fill="#f4d6bc" stroke={INK} strokeWidth={11} />
        <g clipPath={`url(#${uid}_head)`}>
          <path d="M 88 222 C 82 110, 146 86, 200 86 C 254 86, 318 110, 312 222 L 280 222 L 274 176 L 126 176 L 120 222 Z" fill="#1d407a" stroke={INK} strokeWidth={10} />
          <path d="M 118 222 L 136 286 M 282 222 L 264 286" stroke="#5c3620" strokeWidth={12} strokeLinecap="round" />
          <ellipse cx={200} cy={196} rx={104} ry={96} fill={`url(#${uid}_cyl)`} />
        </g>
        <ellipse cx={200} cy={196} rx={104} ry={96} fill="none" stroke={INK} strokeWidth={10.5} />

        <text x={200} y={148} textAnchor="middle" fill="#ffffff" fontFamily="Montserrat, sans-serif" fontWeight={900} fontSize={44}>
          A
        </text>
        <PuppetFace cx={200} cy={208} expr={expr} eyeSpacing={38} eyeShiftX={eyeShiftX} browColor="#1e3a8a" mouthYOffset={46} />
      </g>

      <PuppetArm
        sx={262}
        sy={322}
        upperAngle={rightUpper}
        elbowAngle={rightElbow}
        upperLen={54}
        foreLen={48}
        thickness={20}
        sleeveColor="#1d407a"
        skinColor="#6b3d22"
        cuffColor="#6b3d22"
        handStyle={rightHand}
        handContent={
          showShield && shieldHand === "right" ? (
            <VibraniumShieldArt scale={1.1} lightning={shieldLightning} t={t} />
          ) : undefined
        }
      />
    </PuppetStageWrap>
  );
};
