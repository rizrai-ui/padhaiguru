import React from 'react';
import {Composition} from 'remotion';
import {PadhaiGuruIntro} from './PadhaiGuruIntro';
import {PadhaiGuruDemo120} from './PadhaiGuruDemo120';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="PadhaiGuruIntro"
        component={PadhaiGuruIntro}
        durationInFrames={1500}
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="PadhaiGuruDemo120"
        component={PadhaiGuruDemo120}
        durationInFrames={3600}
        fps={30}
        width={1920}
        height={1080}
      />
    </>
  );
};
