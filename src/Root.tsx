import React from "react";
import { Composition } from "remotion";
import syncData from "./data/sync.json";
import { PeterWorthyMjolnir } from "./compositions/PeterWorthyMjolnir";

export const RemotionRoot: React.FC = () => {
  const fps = syncData.fps || 60;
  const durationInFrames = Math.max(120, Math.round((syncData.durationSeconds || 55.0) * fps));

  return (
    <Composition
      id="PeterWorthyMjolnir"
      component={PeterWorthyMjolnir}
      durationInFrames={durationInFrames}
      fps={fps}
      width={1080}
      height={1920}
    />
  );
};
