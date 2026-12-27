import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { MasterEndgameScene } from "../scenes/MasterEndgameScene";
import { OverlayHUD } from "../components/OverlayHUD";

export const PeterWorthyMjolnir: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  return (
    <AbsoluteFill style={{ backgroundColor: "#0a0d14" }}>
      <MasterEndgameScene t={t} />
      <OverlayHUD t={t} />
      <Audio src={staticFile("audio/vo.mp3")} volume={1.0} />
      <Audio src={staticFile("audio/sfx_bed.wav")} volume={0.82} />
    </AbsoluteFill>
  );
};
