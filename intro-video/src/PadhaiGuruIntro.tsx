import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

const PALETTE = {
  bg: '#0D1D22',
  bg2: '#142A31',
  card: '#18343C',
  line: '#264B55',
  ink: '#E6F1EE',
  mute: '#9BB5B9',
  acc: '#F4C47A',
  onAcc: '#3A2606',
  margin: '#7FB5A5',
  ok: '#6FD0A2',
};

const FONT = '"Segoe UI", system-ui, -apple-system, sans-serif';

const FadeScene: React.FC<{duration: number; children: React.ReactNode}> = ({
  duration,
  children,
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(
    frame,
    [0, 14, duration - 14, duration],
    [0, 1, 1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}
  );
  return (
    <AbsoluteFill style={{opacity, fontFamily: FONT, color: PALETTE.ink}}>
      {children}
    </AbsoluteFill>
  );
};

/* Scene 1: Brand Reveal (0 - 6s, 180 frames) */
const SceneIntro: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 12}});
  const subY = interpolate(frame, [15, 35], [24, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const subOp = interpolate(frame, [15, 35], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const langs = ['English', 'हिन्दी', 'ಕನ್ನಡ', 'मराठी'];

  return (
    <FadeScene duration={300}>
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          gap: 28,
          background: `radial-gradient(circle at 50% 42%, rgba(244,196,122,0.16), transparent 58%)`,
        }}
      >
        <div
          style={{
            transform: `scale(${pop})`,
            display: 'flex',
            alignItems: 'center',
            gap: 28,
          }}
        >
          <Img
            src={staticFile('logo.png')}
            style={{
              width: 140,
              height: 140,
              borderRadius: 32,
              boxShadow: '0 20px 50px rgba(0,0,0,0.45)',
            }}
          />
          <div style={{fontSize: 108, fontWeight: 800, letterSpacing: -2}}>
            <span>Padhai</span>
            <span style={{color: PALETTE.acc}}>Guru</span>
          </div>
        </div>

        <div
          style={{
            opacity: subOp,
            transform: `translateY(${subY}px)`,
            fontSize: 40,
            color: PALETTE.mute,
            fontWeight: 500,
          }}
        >
          Voice-first doubt solver for Indian school students (Classes 6–10)
        </div>

        <div style={{display: 'flex', gap: 18, marginTop: 12}}>
          {langs.map((l, i) => {
            const p = spring({
              frame: Math.max(0, frame - (35 + i * 10)),
              fps,
              config: {damping: 13},
            });
            return (
              <div
                key={l}
                style={{
                  transform: `scale(${p})`,
                  padding: '14px 32px',
                  borderRadius: 999,
                  background: PALETTE.card,
                  border: `2px solid ${PALETTE.line}`,
                  fontSize: 30,
                  fontWeight: 600,
                }}
              >
                {l}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </FadeScene>
  );
};

/* Scene 2: Speak Your Doubt (6 - 14s, 240 frames) */
const SceneSpeak: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const micScale = spring({frame, fps, config: {damping: 12}});
  const pulse = 1 + 0.16 * Math.sin(frame * 0.18);
  const query = '“Explain (a + b)² in simple words!”';
  const chars = Math.floor(
    interpolate(frame, [45, 130], [0, query.length], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    })
  );
  const badgeOp = interpolate(frame, [140, 165], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <FadeScene duration={360}>
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          gap: 36,
          padding: 80,
        }}
      >
        <div
          style={{
            fontSize: 34,
            letterSpacing: 3,
            textTransform: 'uppercase',
            color: PALETTE.margin,
            fontWeight: 700,
          }}
        >
          1 · Tap &amp; Speak Your Doubt
        </div>

        <div style={{position: 'relative', transform: `scale(${micScale})`}}>
          <div
            style={{
              position: 'absolute',
              inset: -24,
              borderRadius: '50%',
              border: `4px solid ${PALETTE.acc}`,
              opacity: 0.45,
              transform: `scale(${pulse})`,
            }}
          />
          <div
            style={{
              width: 190,
              height: 190,
              borderRadius: '50%',
              background: PALETTE.acc,
              color: PALETTE.onAcc,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 16px 44px rgba(244,196,122,0.35)',
            }}
          >
            <svg width="86" height="86" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 15a4 4 0 0 0 4-4V6a4 4 0 0 0-8 0v5a4 4 0 0 0 4 4zm6-4a6 6 0 0 1-12 0H4a8 8 0 0 0 7 7.93V22h2v-3.07A8 8 0 0 0 20 11z" />
            </svg>
          </div>
        </div>

        {/* Waveform */}
        <div style={{display: 'flex', gap: 10, alignItems: 'center', height: 56}}>
          {Array.from({length: 22}).map((_, idx) => {
            const h = 14 + 34 * Math.abs(Math.sin(frame * 0.24 + idx * 0.55));
            return (
              <div
                key={idx}
                style={{
                  width: 8,
                  height: h,
                  borderRadius: 6,
                  background: PALETTE.acc,
                  opacity: 0.85,
                }}
              />
            );
          })}
        </div>

        <div
          style={{
            background: PALETTE.card,
            border: `2px solid ${PALETTE.line}`,
            borderRadius: 24,
            padding: '26px 48px',
            fontSize: 46,
            fontWeight: 700,
            minHeight: 110,
            display: 'flex',
            alignItems: 'center',
          }}
        >
          {query.slice(0, chars)}
        </div>

        <div style={{opacity: badgeOp, fontSize: 30, color: PALETTE.mute}}>
          Understands English, Hindi, Hinglish &amp; regional speech — no typing needed
        </div>
      </AbsoluteFill>
    </FadeScene>
  );
};

/* Scene 3: Step-by-step Visual Player (14 - 25s, 330 frames) */
const SceneVisual: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const step = frame < 75 ? 0 : frame < 150 ? 1 : frame < 225 ? 2 : 3;
  const captions = [
    'Step 1: Start with a square of side (a + b)',
    'Step 2: Inside are squares of area a² and b²',
    'Step 3: Plus two identical rectangles of area ab',
    'Step 4: Total area = a² + 2ab + b²',
  ];
  const cardIn = spring({frame, fps, config: {damping: 14}});

  return (
    <FadeScene duration={315}>
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          padding: 70,
          gap: 28,
        }}
      >
        <div
          style={{
            fontSize: 34,
            letterSpacing: 3,
            textTransform: 'uppercase',
            color: PALETTE.margin,
            fontWeight: 700,
          }}
        >
          2 · Visual + Spoken Step-by-Step Answer
        </div>

        <div
          style={{
            transform: `scale(${cardIn})`,
            display: 'flex',
            gap: 54,
            alignItems: 'center',
            background: PALETTE.card,
            border: `2px solid ${PALETTE.line}`,
            borderLeft: `10px solid ${PALETTE.margin}`,
            borderRadius: 28,
            padding: '44px 56px',
            width: 1560,
          }}
        >
          {/* Animated (a+b)^2 geometric proof */}
          <svg width="460" height="440" viewBox="0 0 260 245">
            <text x="100" y="20" textAnchor="middle" fontSize="15" fontWeight="700" fill={PALETTE.mute}>a</text>
            <text x="192" y="20" textAnchor="middle" fontSize="15" fontWeight="700" fill={PALETTE.mute}>b</text>
            <text x="18" y="96" textAnchor="middle" fontSize="15" fontWeight="700" fill={PALETTE.mute}>a</text>
            <text x="18" y="188" textAnchor="middle" fontSize="15" fontWeight="700" fill={PALETTE.mute}>b</text>

            <rect
              x="44" y="36" width="114" height="114" rx="5"
              fill={step >= 1 ? 'rgba(127,181,165,0.42)' : PALETTE.bg2}
              stroke={step >= 3 ? PALETTE.ink : PALETTE.line}
              strokeWidth={step >= 3 ? 2.5 : 1.5}
            />
            <rect
              x="158" y="36" width="66" height="114" rx="5"
              fill={step >= 2 ? 'rgba(111,208,162,0.3)' : PALETTE.bg2}
              stroke={step >= 3 ? PALETTE.ink : PALETTE.line}
              strokeWidth={step >= 3 ? 2.5 : 1.5}
            />
            <rect
              x="44" y="150" width="114" height="66" rx="5"
              fill={step >= 2 ? 'rgba(111,208,162,0.3)' : PALETTE.bg2}
              stroke={step >= 3 ? PALETTE.ink : PALETTE.line}
              strokeWidth={step >= 3 ? 2.5 : 1.5}
            />
            <rect
              x="158" y="150" width="66" height="66" rx="5"
              fill={step >= 1 ? 'rgba(244,196,122,0.52)' : PALETTE.bg2}
              stroke={step >= 3 ? PALETTE.ink : PALETTE.line}
              strokeWidth={step >= 3 ? 2.5 : 1.5}
            />

            {step === 0 && (
              <text x="134" y="132" textAnchor="middle" fontSize="18" fontWeight="700" fill={PALETTE.ink}>
                (a + b) × (a + b)
              </text>
            )}
            {step >= 1 && (
              <>
                <text x="101" y="98" textAnchor="middle" fontSize="22" fontWeight="800" fill={PALETTE.ink}>a²</text>
                <text x="191" y="190" textAnchor="middle" fontSize="19" fontWeight="800" fill={PALETTE.ink}>b²</text>
              </>
            )}
            {step >= 2 && (
              <>
                <text x="191" y="98" textAnchor="middle" fontSize="18" fontWeight="700" fill={PALETTE.ink}>ab</text>
                <text x="101" y="189" textAnchor="middle" fontSize="18" fontWeight="700" fill={PALETTE.ink}>ab</text>
              </>
            )}
          </svg>

          <div style={{flex: 1, display: 'flex', flexDirection: 'column', gap: 22}}>
            <div style={{fontSize: 48, fontWeight: 800}}>(a + b)² = a² + 2ab + b²</div>
            <div
              style={{
                fontSize: 34,
                color: PALETTE.acc,
                fontWeight: 700,
                background: 'rgba(244,196,122,0.12)',
                padding: '16px 24px',
                borderRadius: 14,
              }}
            >
              {captions[step]}
            </div>
            <div style={{fontSize: 28, color: PALETTE.mute, lineHeight: 1.5}}>
              Synced sentence-by-sentence with voice, everyday Indian analogies, plus Pythagoras &amp; Water Cycle diagrams.
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </FadeScene>
  );
};

/* Scene 4: Voice Quick Check Quiz (25 - 31s, 180 frames) */
const SceneQuiz: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const cardIn = spring({frame, fps, config: {damping: 13}});
  const answered = frame >= 75;
  const feedbackOp = interpolate(frame, [95, 115], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <FadeScene duration={270}>
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          gap: 32,
          padding: 80,
        }}
      >
        <div
          style={{
            fontSize: 34,
            letterSpacing: 3,
            textTransform: 'uppercase',
            color: PALETTE.acc,
            fontWeight: 700,
          }}
        >
          3 · Active Recall Voice Quiz
        </div>

        <div
          style={{
            transform: `scale(${cardIn})`,
            background: PALETTE.card,
            border: `2px solid ${PALETTE.line}`,
            borderLeft: `10px solid ${PALETTE.acc}`,
            borderRadius: 28,
            padding: '44px 56px',
            width: 1160,
            display: 'flex',
            flexDirection: 'column',
            gap: 26,
          }}
        >
          <div style={{fontSize: 40, fontWeight: 700}}>
            “In (a + b)², what is the middle term?”
          </div>

          <div style={{display: 'flex', gap: 18, alignItems: 'center'}}>
            <div
              style={{
                flex: 1,
                background: PALETTE.bg2,
                border: `2px solid ${answered ? PALETTE.ok : PALETTE.line}`,
                borderRadius: 16,
                padding: '20px 28px',
                fontSize: 38,
                fontWeight: 700,
                color: answered ? PALETTE.ink : PALETTE.mute,
              }}
            >
              {answered ? '“2ab”' : 'Listening for student answer…'}
            </div>
          </div>

          <div
            style={{
              opacity: feedbackOp,
              fontSize: 36,
              fontWeight: 800,
              color: PALETTE.ok,
            }}
          >
            ✓ Correct! Well done.
          </div>
        </div>
      </AbsoluteFill>
    </FadeScene>
  );
};

/* Scene 5: Outro (31 - 36s, 150 frames) */
const SceneOutro: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 12}});

  return (
    <FadeScene duration={255}>
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          gap: 28,
          background: `radial-gradient(circle at 50% 45%, rgba(244,196,122,0.18), transparent 60%)`,
        }}
      >
        <div
          style={{
            transform: `scale(${pop})`,
            display: 'flex',
            alignItems: 'center',
            gap: 24,
          }}
        >
          <Img
            src={staticFile('logo.png')}
            style={{width: 120, height: 120, borderRadius: 28}}
          />
          <div style={{fontSize: 96, fontWeight: 800}}>
            <span>Padhai</span>
            <span style={{color: PALETTE.acc}}>Guru</span>
          </div>
        </div>
        <div style={{fontSize: 40, fontWeight: 600, color: PALETTE.ink}}>
          Built for Bharat · Voice-First · Visual · Grounded
        </div>
        <div style={{fontSize: 28, color: PALETTE.mute}}>
          Scaler × Wispr Flow Hackathon
        </div>
      </AbsoluteFill>
    </FadeScene>
  );
};

export const PadhaiGuruIntro: React.FC = () => {
  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(160deg, ${PALETTE.bg} 0%, ${PALETTE.bg2} 100%)`,
      }}
    >
      <Audio src={staticFile('audio/bgm.mp3')} volume={0.18} />
      <Sequence from={0} durationInFrames={300}>
        <SceneIntro />
        <Sequence from={10}><Audio src={staticFile('audio/s1.mp3')} /></Sequence>
      </Sequence>
      <Sequence from={300} durationInFrames={360}>
        <SceneSpeak />
        <Sequence from={10}><Audio src={staticFile('audio/s2.mp3')} /></Sequence>
      </Sequence>
      <Sequence from={660} durationInFrames={315}>
        <SceneVisual />
        <Sequence from={10}><Audio src={staticFile('audio/s3.mp3')} /></Sequence>
      </Sequence>
      <Sequence from={975} durationInFrames={270}>
        <SceneQuiz />
        <Sequence from={10}><Audio src={staticFile('audio/s4.mp3')} /></Sequence>
      </Sequence>
      <Sequence from={1245} durationInFrames={255}>
        <SceneOutro />
        <Sequence from={10}><Audio src={staticFile('audio/s5.mp3')} /></Sequence>
      </Sequence>
    </AbsoluteFill>
  );
};
