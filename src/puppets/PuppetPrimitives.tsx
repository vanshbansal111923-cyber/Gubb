import React from "react";

export const INK = "#121318";

export type PuppetExpr =
  | "determined"
  | "calm"
  | "smug"
  | "fierce"
  | "shocked"
  | "happy"
  | "smile_warm"
  | "deadpan"
  | "awkward"
  | "solemn"
  | "struggle"
  | "blink";

export type HandStyle = "fist" | "open" | "palm_up" | "point" | "relax";

export interface BasePuppetProps {
  x?: number; // px center-foot X in 1080x1920 stage
  y?: number; // px foot ground Y in 1080x1920 stage
  scale?: number;
  rotate?: number; // whole-body tilt deg
  flipX?: boolean;
  headTilt?: number; // deg
  eyeShiftX?: number; // px horizontal gaze shift (for looking left/right!)
  bodyBob?: number; // px
  leftUpper?: number; // deg relative to straight down (+ = clockwise/left, - = counter-clockwise/right)
  leftElbow?: number;
  rightUpper?: number;
  rightElbow?: number;
  leftHand?: HandStyle;
  rightHand?: HandStyle;
  expr?: PuppetExpr;
  rimColor?: string;
  rimOpacity?: number;
  shadow?: boolean;
  shadowScale?: number;
  opacity?: number;
  blur?: number;
}

// Deterministic lightning polyline used across Mjolnir, Peter's suit & Cap's shield
export const BoltPath: React.FC<{
  seed: number;
  x0: number;
  y0: number;
  x1: number;
  y1: number;
  spread?: number;
  width?: number;
}> = ({ seed, x0, y0, x1, y1, spread = 14, width = 2.8 }) => {
  const s = (n: number) => Math.sin(seed * 17.3 + n * 43.1);
  const mx1 = x0 + (x1 - x0) * 0.33 + s(1) * spread;
  const my1 = y0 + (y1 - y0) * 0.33 + s(2) * spread;
  const mx2 = x0 + (x1 - x0) * 0.67 + s(3) * spread;
  const my2 = y0 + (y1 - y0) * 0.67 + s(4) * spread;
  const d = `M ${x0.toFixed(1)} ${y0.toFixed(1)} L ${mx1.toFixed(1)} ${my1.toFixed(1)} L ${mx2.toFixed(1)} ${my2.toFixed(1)} L ${x1.toFixed(1)} ${y1.toFixed(1)}`;
  return (
    <g fill="none" strokeLinecap="round" strokeLinejoin="round">
      <path d={d} stroke="#38bdf8" strokeWidth={width * 2.5} opacity={0.55} />
      <path d={d} stroke="#f0feff" strokeWidth={width} />
    </g>
  );
};

// Crisp two-bone jointed tubular arm with rounded elbow seam & cartoon mitten hand
export const PuppetArm: React.FC<{
  sx: number;
  sy: number;
  upperAngle: number;
  elbowAngle: number;
  upperLen?: number;
  foreLen?: number;
  thickness?: number;
  sleeveColor: string;
  skinColor: string;
  cuffColor?: string;
  handStyle?: HandStyle;
  strokeWidth?: number;
  handContent?: React.ReactNode;
}> = ({
  sx,
  sy,
  upperAngle,
  elbowAngle,
  upperLen = 56,
  foreLen = 52,
  thickness = 21,
  sleeveColor,
  skinColor,
  cuffColor,
  handStyle = "relax",
  strokeWidth = 9,
  handContent,
}) => (
  <g transform={`translate(${sx}, ${sy}) rotate(${upperAngle})`}>
    <line x1={0} y1={0} x2={0} y2={upperLen} stroke={INK} strokeWidth={thickness + strokeWidth * 1.4} strokeLinecap="round" />
    <line x1={0} y1={0} x2={0} y2={upperLen} stroke={sleeveColor} strokeWidth={thickness} strokeLinecap="round" />

    <g transform={`translate(0, ${upperLen}) rotate(${elbowAngle})`}>
      <line x1={-thickness * 0.42} y1={0} x2={thickness * 0.42} y2={0} stroke="rgba(18,19,24,0.38)" strokeWidth={4} strokeLinecap="round" />
      <line x1={0} y1={0} x2={0} y2={foreLen} stroke={INK} strokeWidth={thickness - 2 + strokeWidth * 1.4} strokeLinecap="round" />
      <line x1={0} y1={0} x2={0} y2={foreLen} stroke={sleeveColor} strokeWidth={thickness - 2} strokeLinecap="round" />
      {cuffColor && (
        <line x1={0} y1={foreLen * 0.56} x2={0} y2={foreLen * 0.9} stroke={cuffColor} strokeWidth={thickness - 1} strokeLinecap="butt" />
      )}

      <g transform={`translate(0, ${foreLen + 8})`}>
        {handContent}
        {handStyle === "fist" && (
          <>
            <circle cx={0} cy={0} r={thickness * 0.68} fill={skinColor} stroke={INK} strokeWidth={strokeWidth * 0.8} />
            <line x1={-6} y1={2} x2={6} y2={2} stroke={INK} strokeWidth={3.5} strokeLinecap="round" />
          </>
        )}
        {handStyle === "open" && (
          <g>
            <ellipse cx={0} cy={2} rx={thickness * 0.72} ry={thickness * 0.62} fill={skinColor} stroke={INK} strokeWidth={strokeWidth * 0.78} />
            {[-10, -3, 4, 11].map((fx, i) => (
              <line key={i} x1={fx * 0.8} y1={6} x2={fx * 1.15} y2={16} stroke={INK} strokeWidth={8} strokeLinecap="round" />
            ))}
            {[-10, -3, 4, 11].map((fx, i) => (
              <line key={`f${i}`} x1={fx * 0.8} y1={6} x2={fx * 1.15} y2={16} stroke={skinColor} strokeWidth={4} strokeLinecap="round" />
            ))}
            <ellipse cx={-12} cy={0} rx={5} ry={7} fill={skinColor} stroke={INK} strokeWidth={4.5} />
          </g>
        )}
        {handStyle === "palm_up" && (
          <g transform="rotate(-18)">
            <ellipse cx={0} cy={2} rx={thickness * 0.76} ry={thickness * 0.52} fill={skinColor} stroke={INK} strokeWidth={strokeWidth * 0.78} />
            <ellipse cx={-11} cy={-4} rx={5.5} ry={8} fill={skinColor} stroke={INK} strokeWidth={4.5} />
            <ellipse cx={11} cy={1} rx={5.5} ry={7} fill={skinColor} stroke={INK} strokeWidth={4.5} />
          </g>
        )}
        {handStyle === "point" && (
          <g>
            <line x1={0} y1={2} x2={0} y2={20} stroke={INK} strokeWidth={11} strokeLinecap="round" />
            <line x1={0} y1={2} x2={0} y2={20} stroke={skinColor} strokeWidth={5.5} strokeLinecap="round" />
            <circle cx={0} cy={0} r={thickness * 0.64} fill={skinColor} stroke={INK} strokeWidth={strokeWidth * 0.78} />
          </g>
        )}
        {handStyle === "relax" && (
          <g>
            <ellipse cx={0} cy={2} rx={thickness * 0.62} ry={thickness * 0.68} fill={skinColor} stroke={INK} strokeWidth={strokeWidth * 0.76} />
            <ellipse cx={-8} cy={0} rx={4.5} ry={6.5} fill={skinColor} stroke={INK} strokeWidth={4} />
          </g>
        )}
      </g>
    </g>
  </g>
);

export const PuppetLegs: React.FC<{
  lx?: number;
  rx?: number;
  topY?: number;
  footY?: number;
  kneeBendL?: number;
  kneeBendR?: number;
  color?: string;
  bootColor?: string;
  strokeWidth?: number;
}> = ({
  lx = 170,
  rx = 230,
  topY = 468,
  footY = 588,
  kneeBendL = -7,
  kneeBendR = 7,
  color = INK,
  bootColor = INK,
  strokeWidth = 14,
}) => {
  const midY = (topY + footY) * 0.52;
  return (
    <g fill="none" strokeLinecap="round" strokeLinejoin="round">
      <path d={`M ${lx} ${topY} Q ${lx + kneeBendL} ${midY} ${lx} ${footY} L ${lx - 20} ${footY + 3}`} stroke={color} strokeWidth={strokeWidth} />
      <path d={`M ${rx} ${topY} Q ${rx + kneeBendR} ${midY} ${rx} ${footY} L ${rx + 20} ${footY + 3}`} stroke={color} strokeWidth={strokeWidth} />
      {bootColor !== color && (
        <>
          <line x1={lx - 18} y1={footY + 2} x2={lx + 4} y2={footY + 2} stroke={bootColor} strokeWidth={strokeWidth - 2} />
          <line x1={rx - 4} y1={footY + 2} x2={rx + 18} y2={footY + 2} stroke={bootColor} strokeWidth={strokeWidth - 2} />
        </>
      )}
    </g>
  );
};

export const PuppetFace: React.FC<{
  cx: number;
  cy: number;
  expr: PuppetExpr;
  eyeSpacing?: number;
  eyeShiftX?: number;
  browColor?: string;
  lightningEyes?: boolean;
  scale?: number;
  mouthYOffset?: number;
}> = ({
  cx,
  cy,
  expr,
  eyeSpacing = 42,
  eyeShiftX = 0,
  browColor = "#1f1d22",
  lightningEyes = false,
  scale = 1,
  mouthYOffset = 46,
}) => {
  const lx = cx - eyeSpacing;
  const rx = cx + eyeSpacing;
  const my = cy + mouthYOffset;
  const px = Math.max(-7, Math.min(7, eyeShiftX));

  return (
    <g transform={`translate(${cx}, ${cy}) scale(${scale}) translate(${-cx}, ${-cy})`}>
      {expr === "fierce" && lightningEyes ? (
        <g>
          <ellipse cx={lx} cy={cy} rx={17} ry={11} fill="#67f3ff" opacity={0.55} />
          <ellipse cx={rx} cy={cy} rx={17} ry={11} fill="#67f3ff" opacity={0.55} />
          <ellipse cx={lx} cy={cy} rx={12} ry={7.5} fill="#f0feff" />
          <ellipse cx={rx} cy={cy} rx={12} ry={7.5} fill="#f0feff" />
        </g>
      ) : expr === "shocked" ? (
        <g>
          <ellipse cx={lx} cy={cy} rx={24} ry={28} fill="#ffffff" stroke={INK} strokeWidth={7} />
          <ellipse cx={rx} cy={cy} rx={24} ry={28} fill="#ffffff" stroke={INK} strokeWidth={7} />
          <circle cx={lx + px} cy={cy + 2} r={6.5} fill={INK} />
          <circle cx={rx + px} cy={cy + 2} r={6.5} fill={INK} />
        </g>
      ) : expr === "deadpan" ? (
        <g>
          <ellipse cx={lx} cy={cy} rx={19} ry={14} fill="#ffffff" stroke={INK} strokeWidth={6} />
          <ellipse cx={rx} cy={cy} rx={19} ry={14} fill="#ffffff" stroke={INK} strokeWidth={6} />
          <circle cx={lx + px} cy={cy + 1} r={6.5} fill={INK} />
          <circle cx={rx + px} cy={cy + 1} r={6.5} fill={INK} />
        </g>
      ) : expr === "blink" || expr === "struggle" ? (
        <g fill="none" stroke={INK} strokeWidth={7.5} strokeLinecap="round">
          {expr === "struggle" ? (
            <>
              <path d={`M ${lx - 14} ${cy - 8} L ${lx + 10} ${cy + 2} L ${lx - 14} ${cy + 10}`} />
              <path d={`M ${rx + 14} ${cy - 8} L ${rx - 10} ${cy + 2} L ${rx + 14} ${cy + 10}`} />
            </>
          ) : (
            <>
              <path d={`M ${lx - 15} ${cy} Q ${lx} ${cy + 11} ${lx + 15} ${cy}`} />
              <path d={`M ${rx - 15} ${cy} Q ${rx} ${cy + 11} ${rx + 15} ${cy}`} />
            </>
          )}
        </g>
      ) : (
        <g>
          <ellipse cx={lx + px * 0.6} cy={cy} rx={8.8} ry={10.8} fill={INK} />
          <ellipse cx={rx + px * 0.6} cy={cy} rx={8.8} ry={10.8} fill={INK} />
          <circle cx={lx + px * 0.6 - 2.5} cy={cy - 3.5} r={2.8} fill="#ffffff" opacity={0.85} />
          <circle cx={rx + px * 0.6 - 2.5} cy={cy - 3.5} r={2.8} fill="#ffffff" opacity={0.85} />
        </g>
      )}

      <g fill="none" stroke={browColor} strokeWidth={8.5} strokeLinecap="round">
        {expr === "determined" && (
          <>
            <line x1={lx - 20} y1={cy - 26} x2={lx + 17} y2={cy - 17} />
            <line x1={rx + 20} y1={cy - 26} x2={rx - 17} y2={cy - 17} />
          </>
        )}
        {expr === "calm" && (
          <>
            <line x1={lx - 18} y1={cy - 22} x2={lx + 16} y2={cy - 22} />
            <line x1={rx - 16} y1={cy - 22} x2={rx + 18} y2={cy - 22} />
          </>
        )}
        {expr === "fierce" && (
          <>
            <line x1={lx - 22} y1={cy - 30} x2={lx + 19} y2={cy - 13} />
            <line x1={rx + 22} y1={cy - 30} x2={rx - 19} y2={cy - 13} />
          </>
        )}
        {expr === "smug" && (
          <>
            <line x1={lx - 20} y1={cy - 24} x2={lx + 18} y2={cy - 18} />
            <line x1={rx - 18} y1={cy - 20} x2={rx + 20} y2={cy - 28} />
          </>
        )}
        {expr === "shocked" && (
          <>
            <path d={`M ${lx - 20} ${cy - 38} Q ${lx} ${cy - 48} ${lx + 18} ${cy - 38}`} />
            <path d={`M ${rx - 18} ${cy - 38} Q ${rx} ${cy - 48} ${rx + 20} ${cy - 38}`} />
          </>
        )}
        {expr === "deadpan" && (
          <>
            <line x1={lx - 19} y1={cy - 21} x2={lx + 17} y2={cy - 21} />
            <path d={`M ${rx - 18} ${cy - 28} Q ${rx} ${cy - 40} ${rx + 19} ${cy - 24}`} />
          </>
        )}
        {expr === "awkward" && (
          <>
            <line x1={lx - 18} y1={cy - 20} x2={lx + 16} y2={cy - 27} />
            <line x1={rx + 18} y1={cy - 20} x2={rx - 16} y2={cy - 27} />
          </>
        )}
        {(expr === "smile_warm" || expr === "happy") && (
          <>
            <path d={`M ${lx - 18} ${cy - 26} Q ${lx} ${cy - 36} ${lx + 16} ${cy - 26}`} />
            <path d={`M ${rx - 16} ${cy - 26} Q ${rx} ${cy - 36} ${rx + 18} ${cy - 26}`} />
          </>
        )}
        {(expr === "solemn" || expr === "struggle") && (
          <>
            <line x1={lx - 18} y1={cy - 20} x2={lx + 18} y2={cy - 28} />
            <line x1={rx + 18} y1={cy - 20} x2={rx - 18} y2={cy - 28} />
          </>
        )}
      </g>

      <g strokeLinecap="round" strokeLinejoin="round">
        {(expr === "fierce" || expr === "struggle") && (
          <g>
            <rect x={cx - 26} y={my - 9} width={52} height={22} rx={8} fill="#ffffff" stroke={INK} strokeWidth={7} />
            <line x1={cx - 23} y1={my + 2} x2={cx + 23} y2={my + 2} stroke={INK} strokeWidth={4} />
          </g>
        )}
        {expr === "shocked" && (
          <ellipse cx={cx} cy={my + 4} rx={17} ry={14} fill="#26141a" stroke={INK} strokeWidth={7} />
        )}
        {expr === "happy" && (
          <path d={`M ${cx - 24} ${my - 4} Q ${cx} ${my + 26} ${cx + 24} ${my - 4} Z`} fill="#421c22" stroke={INK} strokeWidth={6.5} />
        )}
        {expr === "smile_warm" && (
          <path d={`M ${cx - 22} ${my - 2} Q ${cx} ${my + 18} ${cx + 22} ${my - 2}`} fill="none" stroke={INK} strokeWidth={7.5} />
        )}
        {expr === "awkward" && (
          <path d={`M ${cx - 18} ${my + 4} Q ${cx - 6} ${my - 2}, ${cx + 4} ${my + 6} T ${cx + 20} ${my + 1}`} fill="none" stroke={INK} strokeWidth={6.5} />
        )}
        {expr === "smug" && (
          <path d={`M ${cx - 20} ${my + 2} Q ${cx + 4} ${my + 10} ${cx + 22} ${my - 5}`} fill="none" stroke={INK} strokeWidth={7} />
        )}
        {expr === "deadpan" && (
          <line x1={cx - 16} y1={my + 2} x2={cx + 16} y2={my + 2} stroke={INK} strokeWidth={7} />
        )}
        {(expr === "determined" || expr === "calm" || expr === "solemn" || expr === "blink") && (
          <path
            d={
              expr === "solemn"
                ? `M ${cx - 16} ${my + 2} Q ${cx} ${my - 4} ${cx + 16} ${my + 2}`
                : `M ${cx - 16} ${my} L ${cx + 16} ${my}`
            }
            fill="none"
            stroke={INK}
            strokeWidth={7}
          />
        )}
      </g>
    </g>
  );
};

export const PuppetStageWrap: React.FC<{
  props: BasePuppetProps;
  shadowRx?: number;
  children: React.ReactNode;
}> = ({ props, shadowRx = 82, children }) => {
  const {
    x = 540,
    y = 1320,
    scale = 1,
    rotate = 0,
    flipX = false,
    bodyBob = 0,
    shadow = true,
    shadowScale = 1,
    opacity = 1,
    blur = 0,
  } = props;

  const w = 400;
  const h = 620;
  const style: React.CSSProperties = {
    position: "absolute",
    left: x - (w * scale) / 2,
    top: y - 590 * scale + bodyBob,
    width: w * scale,
    height: h * scale,
    overflow: "visible",
    transformOrigin: `${(w * scale) / 2}px ${590 * scale}px`,
    transform: `rotate(${rotate}deg) scaleX(${flipX ? -1 : 1})`,
    opacity,
    filter: blur > 0.2 ? `blur(${blur.toFixed(1)}px)` : undefined,
    pointerEvents: "none",
  };

  return (
    <div style={style}>
      <svg width="100%" height="100%" viewBox="0 0 400 620" style={{ overflow: "visible" }}>
        {shadow && (
          <ellipse cx={200} cy={594} rx={shadowRx * shadowScale} ry={16 * shadowScale} fill="#0a0c12" opacity={0.44} />
        )}
        {children}
      </svg>
    </div>
  );
};
