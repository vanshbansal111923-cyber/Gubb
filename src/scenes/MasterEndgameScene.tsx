import React from "react";
import { AbsoluteFill } from "remotion";
import syncData from "../data/sync.json";
import { EndgameBattlefieldBG } from "../backgrounds/EndgameBattlefieldBG";
import {
  IronSpiderPuppet,
  ThorEndgamePuppet,
  ThanosArmoredPuppet,
  CapEndgamePuppet,
  MjolnirArt,
} from "../puppets/EndgameHeroes";
import {
  LightningWebSVG,
  SkyLightningStrikeSVG,
  ImpactRingSVG,
  DustSkidSVG,
} from "../vfx/EndgameVFX";
import { BoltPath } from "../puppets/PuppetPrimitives";

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const easeOut = (v: number) => 1 - Math.pow(1 - clamp01(v), 3);

const blinkOnHold = (t: number, shotStart: number, offset = 0) =>
  t - shotStart > 1.25 && ((t + offset) % 3.5) > 3.39;

export const MasterEndgameScene: React.FC<{ t: number }> = ({ t }) => {
  const s = syncData.shots;

  const ordered: Array<[number, number]> = [
    [1, s.s01_hook],
    [2, s.s02_min1_charge],
    [3, s.s03_thor_down],
    [4, s.s04_peter_swing],
    [5, s.s05_peter_lift],
    [6, s.s06_everyone_freeze],
    [7, s.s07_min2_lightning],
    [8, s.s08_web_combo],
    [9, s.s09_thanos_charge],
    [10, s.s10_thanos_pushed],
    [11, s.s11_min3_thor_smile],
    [12, s.s12_lightning_strike],
    [13, s.s13_min4_sword],
    [14, s.s14_cap_catch],
    [15, s.s15_peter_steve_look],
    [16, s.s16_thor_punchline],
  ];

  let shot = 1;
  let shotStart = 0;
  let shotEnd = syncData.durationSeconds;
  for (let i = 0; i < ordered.length; i++) {
    if (t >= ordered[i][1]) {
      shot = ordered[i][0];
      shotStart = ordered[i][1];
      shotEnd = i + 1 < ordered.length ? ordered[i + 1][1] : syncData.durationSeconds;
    }
  }
  const lt = Math.max(0, t - shotStart);
  const dur = Math.max(0.2, shotEnd - shotStart);
  const p = clamp01(lt / dur);
  const bob = Math.sin(t * 4.5) * 6;

  const s5LiftEl = shot === 5 ? lt - 0.28 : -1;
  const s9ClashEl = shot === 9 ? lt - 0.65 : -1;
  const s12StrikeEl = shot === 12 ? lt - 0.52 : -1;
  const s14CatchEl = shot === 14 ? lt - 0.55 : -1;

  const flashAmp = Math.max(
    s5LiftEl >= 0 && s5LiftEl < 0.08 ? (1 - s5LiftEl / 0.08) * 0.55 : 0,
    s9ClashEl >= 0 && s9ClashEl < 0.09 ? (1 - s9ClashEl / 0.09) * 0.72 : 0,
    s12StrikeEl >= 0 && s12StrikeEl < 0.11 ? (1 - s12StrikeEl / 0.11) * 0.85 : 0,
    s14CatchEl >= 0 && s14CatchEl < 0.09 ? (1 - s14CatchEl / 0.09) * 0.68 : 0
  );

  const shakeAmp = Math.max(
    s5LiftEl >= 0 && s5LiftEl < 0.28 ? (1 - s5LiftEl / 0.28) * 10 : 0,
    s9ClashEl >= 0 && s9ClashEl < 0.4 ? (1 - s9ClashEl / 0.4) * 18 : 0,
    s12StrikeEl >= 0 && s12StrikeEl < 0.55 ? (1 - s12StrikeEl / 0.55) * 20 : 0,
    s14CatchEl >= 0 && s14CatchEl < 0.35 ? (1 - s14CatchEl / 0.35) * 14 : 0
  );
  const sx = shakeAmp > 0 ? Math.sin(t * 108) * shakeAmp : 0;
  const sy = shakeAmp > 0 ? Math.cos(t * 94) * shakeAmp : 0;

  let stageTransform = `translate(${sx}px, ${sy}px)`;
  if (shot === 2 || shot === 9) {
    stageTransform += " rotate(-2.5deg) scale(1.06)";
  } else if (shot === 7 || shot === 11 || shot === 16) {
    stageTransform += ` scale(${1.0 + p * 0.08})`;
  } else if (shot === 1) {
    stageTransform += ` scale(${1.04 - p * 0.04})`;
  } else if (shot === 13) {
    stageTransform += ` scale(${1.0 + p * 0.07})`;
  }

  const s6IsThorReact = shot === 6 && p >= 0.44;
  const s15FocusSteve = shot === 15 && p >= 0.5;

  return (
    <AbsoluteFill style={{ backgroundColor: "#0c101a", overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          inset: -24,
          transform: stageTransform,
          transformOrigin: "center center",
        }}
      >
        {shot === 1 && (
          <>
            <EndgameBattlefieldBG mood="storm" panX={-18 + p * 36} zoom={1.05} showArmy t={t} />
            <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
              <ellipse cx={690} cy={1380} rx={120} ry={24} fill="#0a0c12" opacity={0.5} />
              <MjolnirArt x={690} y={1320} scale={1.75} angle={-54} lightning t={t} />
            </svg>
            <IronSpiderPuppet
              x={380}
              y={1415 - (p < 0.25 ? (1 - easeOut(p / 0.25)) * 220 : 0)}
              scale={1.24}
              bodyBob={p >= 0.25 ? bob * 0.5 : 0}
              headTilt={6}
              eyeShiftX={6}
              eyeMode="wide"
              leftUpper={28}
              leftElbow={-30}
              rightUpper={-48}
              rightElbow={-30}
              rightHand="open"
              lightningAura={p > 0.55}
              t={t}
            />
          </>
        )}

        {shot === 2 && (
          <>
            <EndgameBattlefieldBG mood="battle" panX={40 - p * 85} zoom={1.08} showArmy t={t} />
            <ThanosArmoredPuppet
              x={700 - easeOut(p) * 200}
              y={1425}
              scale={1.34 + p * 0.14}
              rotate={-6}
              flipX
              leftUpper={42}
              leftElbow={-22}
              rightUpper={-118 + Math.sin(t * 9) * 14}
              rightElbow={-18}
              swordAngle={22}
              expr="fierce"
            />
            <DustSkidSVG x={840 - easeOut(p) * 180} y={1425} elapsed={p} />
          </>
        )}

        {shot === 3 && (
          <>
            <EndgameBattlefieldBG mood="battle" panX={p * 26} zoom={1.04} t={t} />
            <ThorEndgamePuppet
              x={325}
              y={1450}
              scale={1.18}
              rotate={6}
              kneeling
              leftUpper={26}
              leftElbow={-18}
              rightUpper={-46}
              rightElbow={-32}
              expr="struggle"
            />
            <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
              <ellipse cx={765} cy={1380} rx={115} ry={22} fill="#0a0c12" opacity={0.48} />
              <MjolnirArt x={765} y={1330} scale={1.55} angle={-68} lightning t={t} />
            </svg>
          </>
        )}

        {shot === 4 && (
          <>
            <EndgameBattlefieldBG mood="battle" panX={-45 + p * 90} zoom={1.04} t={t} />
            {(() => {
              const px = 110 + p * 790;
              const py = 740 + Math.sin(p * Math.PI) * 180;
              return (
                <>
                  <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
                    <line x1={300} y1={-40} x2={px + 42} y2={py - 190} stroke="#f8fafc" strokeWidth={7} strokeLinecap="round" />
                  </svg>
                  <IronSpiderPuppet
                    x={px}
                    y={py + 210}
                    scale={1.02}
                    rotate={-18 + p * 36}
                    eyeMode="normal"
                    leftUpper={32}
                    leftElbow={-35}
                    rightUpper={-142}
                    rightElbow={-18}
                    shadow={false}
                  />
                </>
              );
            })()}
            {(() => {
              const rattle = p > 0.35 ? Math.sin(t * 72) * 14 : 0;
              const liftY = p > 0.55 ? (p - 0.55) * 45 : 0;
              return (
                <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
                  <ellipse cx={540} cy={1395} rx={120} ry={24} fill="#0a0c12" opacity={0.45} />
                  <MjolnirArt x={540 + rattle} y={1340 - liftY} scale={1.72} angle={-54 + rattle * 0.8} lightning={p > 0.3} t={t} />
                  {p > 0.35 && (
                    <g opacity={0.7}>
                      <path d="M 420 1280 Q 400 1320, 420 1355" fill="none" stroke="#e0fcff" strokeWidth={5} strokeLinecap="round" />
                      <path d="M 660 1280 Q 680 1320, 660 1355" fill="none" stroke="#e0fcff" strokeWidth={5} strokeLinecap="round" />
                    </g>
                  )}
                </svg>
              );
            })()}
          </>
        )}

        {shot === 5 && (
          <>
            <EndgameBattlefieldBG mood="storm" panX={p * 24} zoom={1.08} t={t} />
            <IronSpiderPuppet
              x={540}
              y={1425}
              scale={1.28}
              bodyBob={bob * 0.4}
              headTilt={-4}
              eyeMode={s5LiftEl >= 0 ? "electric" : "wide"}
              holdMjolnir
              mjolnirHand="right"
              rightUpper={-42 - easeOut(clamp01(lt / 0.32)) * 100}
              rightElbow={-16}
              mjolnirAngle={155}
              lightningAura={s5LiftEl >= 0}
              t={t}
            />
            <ImpactRingSVG cx={678} cy={851} elapsed={s5LiftEl} color="#7ce8ff" />
          </>
        )}

        {shot === 6 && !s6IsThorReact && (
          <>
            <EndgameBattlefieldBG mood="battle" panX={0} zoom={1.02} showArmy armyFrozen t={t} />
            <ThanosArmoredPuppet
              x={780}
              y={1410}
              scale={1.08}
              flipX
              rightUpper={-68}
              rightElbow={-12}
              swordAngle={30}
              expr="shocked"
            />
            <IronSpiderPuppet
              x={290}
              y={1415}
              scale={1.08}
              eyeMode="wide"
              holdMjolnir
              mjolnirHand="right"
              rightUpper={-118}
              rightElbow={-16}
              mjolnirAngle={135}
              lightningAura
              t={t}
            />
          </>
        )}

        {shot === 6 && s6IsThorReact && (
          <>
            <EndgameBattlefieldBG mood="battle" zoom={1.16} t={t} />
            <ThorEndgamePuppet
              x={540}
              y={1790}
              scale={2.15}
              headTilt={4}
              leftUpper={32}
              leftElbow={-45}
              rightUpper={-32}
              rightElbow={45}
              leftHand="open"
              rightHand="open"
              expr="shocked"
              shadow={false}
            />
          </>
        )}

        {shot === 7 && (
          <>
            <EndgameBattlefieldBG mood="storm" panX={-20 + p * 40} zoom={1.12} t={t} />
            <IronSpiderPuppet
              x={540}
              y={1570}
              scale={1.68}
              bodyBob={bob * 0.45}
              eyeMode="electric"
              holdMjolnir
              mjolnirHand="right"
              rightUpper={-136}
              rightElbow={-18}
              mjolnirAngle={148}
              leftUpper={38}
              leftElbow={-36}
              lightningAura
              t={t}
              shadow={false}
            />
            <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
              <BoltPath seed={Math.floor(t * 20)} x0={110} y0={420} x1={420} y1={840} spread={44} width={4.2} />
              <BoltPath seed={Math.floor(t * 20) + 5} x0={960} y0={480} x1={670} y1={860} spread={42} width={4.2} />
            </svg>
          </>
        )}

        {shot === 8 && (
          <>
            <EndgameBattlefieldBG mood="storm" panX={-32 + p * 64} zoom={1.06} showArmy t={t} />
            <IronSpiderPuppet
              x={280}
              y={1410}
              scale={1.18}
              headTilt={-4}
              eyeMode="electric"
              holdMjolnir
              mjolnirHand="left"
              leftUpper={130}
              leftElbow={14}
              mjolnirAngle={-140}
              rightUpper={-78}
              rightElbow={-12}
              rightHand="point"
              lightningAura
              t={t}
            />
            <LightningWebSVG x0={477} y0={1107} x1={960} y1={945} t={t} />
          </>
        )}

        {shot === 9 && (
          <>
            <EndgameBattlefieldBG mood="storm" panX={-24 + p * 48} zoom={1.08} t={t} />
            <IronSpiderPuppet
              x={305}
              y={1410}
              scale={1.16}
              rotate={4}
              eyeMode="electric"
              holdMjolnir
              mjolnirHand="right"
              rightUpper={-95}
              rightElbow={-20}
              mjolnirAngle={135}
              lightningAura
              t={t}
            />
            <ThanosArmoredPuppet
              x={790 + (s9ClashEl > 0 ? easeOut(s9ClashEl / 0.35) * 40 : 0)}
              y={1420}
              scale={1.18}
              flipX
              rightUpper={-75}
              rightElbow={10}
              swordAngle={65}
              expr={s9ClashEl >= 0 ? "shocked" : "fierce"}
            />
            <ImpactRingSVG cx={558} cy={989} elapsed={s9ClashEl} color="#7ce8ff" />
          </>
        )}

        {shot === 10 && (
          <>
            <EndgameBattlefieldBG mood="battle" panX={-38 + p * 76} zoom={1.05} t={t} />
            <IronSpiderPuppet
              x={260}
              y={1410}
              scale={1.12}
              eyeMode="electric"
              holdMjolnir
              mjolnirHand="right"
              rightUpper={-72}
              rightElbow={-24}
              mjolnirAngle={125}
              lightningAura
              t={t}
            />
            <ThanosArmoredPuppet
              x={620 + easeOut(p) * 235}
              y={1420}
              scale={1.14}
              rotate={10}
              flipX
              rightUpper={-45}
              rightElbow={25}
              swordAngle={30}
              expr="shocked"
            />
            <DustSkidSVG x={660 + easeOut(p) * 235} y={1420} elapsed={p} />
          </>
        )}

        {shot === 11 && (
          <>
            <EndgameBattlefieldBG mood="warm" panX={-16 + p * 32} zoom={1.14} t={t} />
            <ThorEndgamePuppet
              x={540}
              y={1750}
              scale={1.98}
              bodyBob={bob * 0.35}
              headTilt={-3}
              leftUpper={24}
              leftElbow={-22}
              rightUpper={-24}
              rightElbow={20}
              showStormbreaker
              axeAngle={142}
              expr={blinkOnHold(t, shotStart) ? "blink" : "smile_warm"}
              rimColor="#ffe49e"
              shadow={false}
            />
          </>
        )}

        {shot === 12 && (
          <>
            <EndgameBattlefieldBG mood="storm" panX={-24 + p * 48} zoom={1.04} showArmy t={t} />
            <IronSpiderPuppet
              x={270}
              y={1410}
              scale={1.14}
              rotate={-4}
              eyeMode="electric"
              holdMjolnir
              mjolnirHand="right"
              rightUpper={-148}
              rightElbow={-12}
              mjolnirAngle={140}
              lightningAura
              t={t}
            />
            <SkyLightningStrikeSVG targetX={780} targetY={1370} t={t} active={s12StrikeEl >= 0} />
            <ImpactRingSVG cx={780} cy={1370} elapsed={s12StrikeEl} color="#7ce8ff" />
            <ImpactRingSVG cx={780} cy={1370} elapsed={s12StrikeEl - 0.1} dust />
          </>
        )}

        {shot === 13 && (
          <>
            <EndgameBattlefieldBG mood="crimson" panX={30 - p * 60} zoom={1.08} t={t} />
            <ThanosArmoredPuppet
              x={540}
              y={1445}
              scale={1.48 + p * 0.1}
              headTilt={-4}
              leftUpper={32}
              leftElbow={-28}
              rightUpper={-145}
              rightElbow={-12}
              swordAngle={12}
              expr="fierce"
              rimColor="#ff9a52"
            />
          </>
        )}

        {shot === 14 && (
          <>
            <EndgameBattlefieldBG mood="storm" panX={-18 + p * 36} zoom={1.04} t={t} />
            <IronSpiderPuppet
              x={175}
              y={1405}
              scale={1.0}
              eyeMode="electric"
              holdMjolnir
              mjolnirHand="right"
              rightUpper={-74}
              rightElbow={-18}
              mjolnirAngle={178}
              lightningAura
              t={t}
            />
            <CapEndgamePuppet
              x={615}
              y={1420}
              scale={1.08}
              showShield
              shieldHand="left"
              shieldLightning={s14CatchEl >= -0.05}
              leftUpper={68}
              leftElbow={22}
              rightUpper={-24}
              rightElbow={24}
              expr="determined"
              t={t}
            />
            <ThanosArmoredPuppet
              x={905}
              y={1420}
              scale={1.08}
              flipX
              rightUpper={-108}
              rightElbow={-18}
              swordAngle={25}
              expr="shocked"
            />
            <ImpactRingSVG cx={433} cy={1152} elapsed={s14CatchEl} color="#7ce8ff" />
          </>
        )}

        {shot === 15 && (
          <>
            <EndgameBattlefieldBG
              mood="battle"
              panX={s15FocusSteve ? 22 : -22}
              zoom={1.08}
              t={t}
            />
            <IronSpiderPuppet
              x={290}
              y={1425}
              scale={s15FocusSteve ? 1.14 : 1.24}
              headTilt={6}
              eyeShiftX={9}
              eyeMode="wide"
              holdMjolnir
              mjolnirHand="right"
              rightUpper={-26}
              rightElbow={18}
              mjolnirAngle={125}
              lightningAura
              t={t}
            />
            <CapEndgamePuppet
              x={790}
              y={1425}
              scale={s15FocusSteve ? 1.24 : 1.14}
              headTilt={-6}
              eyeShiftX={-7}
              showShield
              shieldHand="left"
              shieldLightning
              leftUpper={38}
              leftElbow={-32}
              expr="awkward"
              t={t}
            />
          </>
        )}

        {shot === 16 && (
          <>
            <EndgameBattlefieldBG mood="warm" panX={0} zoom={1.16} t={t} />
            <ThorEndgamePuppet
              x={540}
              y={1795}
              scale={2.15}
              bodyBob={bob * 0.25}
              eyeShiftX={Math.sin(lt * 5.2) * 7}
              headTilt={Math.sin(lt * 2.8) * 3.5}
              leftUpper={28}
              leftElbow={-58}
              rightUpper={-16}
              rightElbow={14}
              leftHand="palm_up"
              showStormbreaker
              axeAngle={142}
              expr="deadpan"
              shadow={false}
            />
          </>
        )}
      </div>

      {flashAmp > 0.01 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "#e8fdff",
            opacity: flashAmp,
            pointerEvents: "none",
          }}
        />
      )}

      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "radial-gradient(ellipse at center, transparent 56%, rgba(6,8,14,0.42) 100%)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
