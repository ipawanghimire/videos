import React from 'react';
import { Composition } from 'remotion';
import { MainShort } from './MainShort';
import captionsData from './data/captions.json';

export const RemotionRoot: React.FC = () => {
  const fps = captionsData.fps || 30;
  const durationInFrames = Math.max(90, captionsData.totalFrames || 90);

  return (
    <>
      <Composition
        id="MainShort"
        component={MainShort}
        durationInFrames={durationInFrames}
        fps={fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="MainShort2K"
        component={MainShort}
        durationInFrames={durationInFrames}
        fps={fps}
        width={1440}
        height={2560}
      />
    </>
  );
};
