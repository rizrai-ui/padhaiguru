import React from 'react';
import {Composition} from 'remotion';
import {PadhaiGuruIntro} from './PadhaiGuruIntro';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="PadhaiGuruIntro"
      component={PadhaiGuruIntro}
      durationInFrames={1500}
      fps={30}
      width={1920}
      height={1080}
    />
  );
};
