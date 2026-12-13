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

const BG = '#0d1d22';
const BG2 = '#091418';
const CARD = '#142a31';
const LINE = '#24424b';
const INK = '#e6f1ee';
const MUTE = '#8fa9ad';
const ACC = '#f4c47a';
const ONACC = '#3a2606';
const MINT = '#6fd0a2';

const fontStack = '"Noto Sans Devanagari","Segoe UI",system-ui,sans-serif';

const Badge: React.FC<{text: string; color?: string}> = ({text, color = ACC}) => (
  <div
    style={{
      display: 'inline-block',
      padding: '8px 20px',
      borderRadius: 999,
      background: 'rgba(20,42,49,0.9)',
      border: `1.5px solid ${color}`,
      color,
      fontSize: 20,
      fontWeight: 700,
      letterSpacing: '0.1em',
      textTransform: 'uppercase',
    }}
  >
    {text}
  </div>
);

const Scene1Hook: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 14}});
  const op = interpolate(f, [0, 18], [0, 1], {extrapolateRight: 'clamp'});
  const pulse = 1 + Math.sin(f * 0.14) * 0.04;

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 75% 25%, rgba(244,196,122,0.14), transparent 50%), linear-gradient(155deg, ${BG}, ${BG2})`,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 90,
        fontFamily: fontStack,
        color: INK,
        opacity: op,
      }}
    >
      <div style={{textAlign: 'center', maxWidth: 1200, transform: `scale(${0.92 + s * 0.08})`}}>
        <div style={{display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22, marginBottom: 30}}>
          <Img
            src={staticFile('logo.png')}
            style={{width: 108, height: 108, borderRadius: 24, boxShadow: '0 12px 32px rgba(0,0,0,0.4)'}}
          />
          <div style={{fontSize: 76, fontWeight: 800, letterSpacing: -1}}>
            Padhai<span style={{color: ACC}}>Guru</span>
          </div>
        </div>
        <Badge text="Voice-First NCERT Tutor · Class 6–10" />
        <h1 style={{fontSize: 54, fontWeight: 800, margin: '34px 0 22px', lineHeight: 1.2}}>
          Text chatbots fail students on budget Android phones.
        </h1>
        <p style={{fontSize: 30, color: MUTE, lineHeight: 1.45, margin: '0 auto 44px', maxWidth: 960}}>
          Typing <span style={{color: INK, fontWeight: 700}}>(a + b)²</span> or{' '}
          <span style={{color: INK, fontWeight: 700}}>CO₂</span> is hard. Speaking your doubt in your own language is effortless.
        </p>
        <div
          style={{
            width: 118,
            height: 118,
            borderRadius: '50%',
            background: ACC,
            color: ONACC,
            margin: '0 auto',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: 48,
            transform: `scale(${pulse})`,
            boxShadow: '0 0 0 18px rgba(244,196,122,0.18)',
          }}
        >
          🎙️
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Scene2Landing: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const slide = spring({frame: f, fps, config: {damping: 15}});
  const langs = ['English', 'हिन्दी', 'मराठी', 'ಕನ್ನಡ'];
  const activeIdx = Math.floor(f / 90) % 4;

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(155deg, ${BG}, ${BG2})`,
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '70px 110px',
        fontFamily: fontStack,
        color: INK,
      }}
    >
      <div style={{width: 820, transform: `translateX(${(1 - slide) * -40}px)`}}>
        <Badge text="Step 1 · Regional Voice-First UI" color={MINT} />
        <h2 style={{fontSize: 54, fontWeight: 800, margin: '26px 0 22px', lineHeight: 1.18}}>
          4 tested Indian languages. Zero guesswork.
        </h2>
        <p style={{fontSize: 28, color: MUTE, lineHeight: 1.5, marginBottom: 34}}>
          Students pick <b style={{color: INK}}>English, Hindi, Marathi, or Kannada</b> and their class (6–10), then tap to speak.
        </p>
        <div style={{display: 'flex', flexWrap: 'wrap', gap: 16}}>
          {langs.map((l, idx) => (
            <div
              key={l}
              style={{
                padding: '14px 26px',
                borderRadius: 14,
                background: idx === activeIdx ? ACC : CARD,
                color: idx === activeIdx ? ONACC : INK,
                border: `1.5px solid ${idx === activeIdx ? ACC : LINE}`,
                fontSize: 26,
                fontWeight: 700,
              }}
            >
              {l}
            </div>
          ))}
        </div>
        <p style={{fontSize: 22, color: MINT, marginTop: 28, fontWeight: 600}}>
          ✓ Unverified languages stay marked "Coming soon" to protect science accuracy
        </p>
      </div>

      {/* Mobile Phone Mockup */}
      <div
        style={{
          width: 410,
          height: 820,
          borderRadius: 46,
          background: BG2,
          border: `6px solid ${LINE}`,
          padding: 26,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'space-between',
          boxShadow: '0 28px 70px rgba(0,0,0,0.55)',
          transform: `translateY(${(1 - slide) * 40}px)`,
        }}
      >
        <div style={{textAlign: 'center'}}>
          <Img src={staticFile('logo.png')} style={{width: 60, height: 60, borderRadius: 14, margin: '0 auto 8px'}} />
          <div style={{fontSize: 32, fontWeight: 800}}>
            Padhai<span style={{color: ACC}}>Guru</span>
          </div>
          <div style={{display: 'flex', gap: 10, justifyContent: 'center', marginTop: 16}}>
            <div style={{background: CARD, border: `1px solid ${LINE}`, borderRadius: 10, padding: '8px 22px', fontSize: 18}}>
              {langs[activeIdx]} ▾
            </div>
            <div style={{background: CARD, border: `1px solid ${LINE}`, borderRadius: 10, padding: '8px 16px', fontSize: 18}}>
              Class 8 ▾
            </div>
          </div>
        </div>

        <div
          style={{
            width: '100%',
            background: CARD,
            border: `1px solid ${LINE}`,
            borderRadius: 22,
            padding: '28px 20px',
            textAlign: 'center',
          }}
        >
          <div style={{fontSize: 22, fontWeight: 700, marginBottom: 20}}>Ask your doubt</div>
          <div
            style={{
              width: 132,
              height: 132,
              borderRadius: '50%',
              background: ACC,
              color: ONACC,
              margin: '0 auto 14px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: 52,
            }}
          >
            🎙️
          </div>
          <div style={{fontSize: 16, color: MUTE}}>Tap to speak</div>
          <div
            style={{
              marginTop: 18,
              background: BG,
              border: `1px solid ${LINE}`,
              borderRadius: 12,
              padding: '12px 14px',
              fontSize: 15,
              color: MUTE,
              textAlign: 'left',
            }}
          >
            Or type your question here...
          </div>
        </div>

        <div style={{width: '100%', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10}}>
          {['Gravity', '(a + b)² identity', 'Photosynthesis', 'Friction'].map(c => (
            <div
              key={c}
              style={{
                background: CARD,
                border: `1px solid ${LINE}`,
                borderRadius: 12,
                padding: '10px 12px',
                fontSize: 15,
                fontWeight: 600,
              }}
            >
              {c}
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Scene3VisualMath: React.FC = () => {
  const f = useCurrentFrame();
  const step = Math.min(2, Math.floor(f / 210));
  const captions = [
    'Step 1: Start with a square of side (a + b)',
    'Step 2: Split into a², b², and two a × b rectangles',
    'Step 3: Total area = a² + 2ab + b²',
  ];

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 25% 50%, rgba(111,208,162,0.12), transparent 50%), linear-gradient(155deg, ${BG}, ${BG2})`,
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '70px 100px',
        fontFamily: fontStack,
        color: INK,
      }}
    >
      <div style={{width: 780}}>
        <Badge text="Step 2 · Synced Visuals & Math Speech" />
        <h2 style={{fontSize: 52, fontWeight: 800, margin: '24px 0 20px', lineHeight: 1.18}}>
          (a + b)² built step-by-step with the voice
        </h2>
        <div style={{display: 'flex', flexDirection: 'column', gap: 16, marginTop: 24}}>
          {[
            'SQLite + FTS5 retrieves the exact NCERT lesson',
            'Interactive SVG highlights each piece as it speaks',
            'Normalizes ², ×, ÷, CO₂, H₂O & "e.g." → "for example"',
          ].map(pt => (
            <div
              key={pt}
              style={{
                background: CARD,
                border: `1px solid ${LINE}`,
                borderLeft: `5px solid ${ACC}`,
                borderRadius: 14,
                padding: '16px 22px',
                fontSize: 24,
              }}
            >
              {pt}
            </div>
          ))}
        </div>
      </div>

      {/* Interactive SVG Card */}
      <div
        style={{
          width: 720,
          background: CARD,
          border: `2px solid ${LINE}`,
          borderRadius: 28,
          padding: 40,
          boxShadow: '0 24px 60px rgba(0,0,0,0.45)',
        }}
      >
        <div style={{display: 'flex', justifyContent: 'space-between', color: MUTE, fontSize: 22, marginBottom: 24}}>
          <span>Interactive Visual Player</span>
          <span style={{color: ACC, fontWeight: 700}}>Step {step + 1} / 3</span>
        </div>

        <svg viewBox="0 0 260 260" style={{width: 380, height: 380, display: 'block', margin: '0 auto'}}>
          {/* a^2 */}
          <rect
            x="20"
            y="20"
            width="130"
            height="130"
            rx="10"
            fill={step >= 0 ? 'rgba(244,196,122,0.28)' : BG}
            stroke={ACC}
            strokeWidth="3"
          />
          <text x="85" y="92" textAnchor="middle" fill={INK} fontSize="24" fontWeight="800">
            a²
          </text>
          {/* ab top-right */}
          <rect
            x="156"
            y="20"
            width="84"
            height="130"
            rx="10"
            fill={step >= 1 ? 'rgba(111,208,162,0.28)' : BG}
            stroke={step >= 1 ? MINT : LINE}
            strokeWidth="3"
          />
          <text x="198" y="92" textAnchor="middle" fill={INK} fontSize="20" fontWeight="700">
            ab
          </text>
          {/* ab bottom-left */}
          <rect
            x="20"
            y="156"
            width="130"
            height="84"
            rx="10"
            fill={step >= 1 ? 'rgba(111,208,162,0.28)' : BG}
            stroke={step >= 1 ? MINT : LINE}
            strokeWidth="3"
          />
          <text x="85" y="205" textAnchor="middle" fill={INK} fontSize="20" fontWeight="700">
            ab
          </text>
          {/* b^2 */}
          <rect
            x="156"
            y="156"
            width="84"
            height="84"
            rx="10"
            fill={step >= 2 ? 'rgba(244,196,122,0.35)' : BG}
            stroke={step >= 2 ? ACC : LINE}
            strokeWidth="3"
          />
          <text x="198" y="205" textAnchor="middle" fill={INK} fontSize="20" fontWeight="800">
            b²
          </text>
        </svg>

        <div style={{textAlign: 'center', fontSize: 26, fontWeight: 700, marginTop: 24, color: MINT}}>
          {captions[step]}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Scene4All200Relaxed: React.FC = () => {
  const f = useCurrentFrame();
  const relaxed = f > 240;

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(155deg, ${BG}, ${BG2})`,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 90,
        fontFamily: fontStack,
        color: INK,
      }}
    >
      <div style={{width: '100%', maxWidth: 1520}}>
        <div style={{textAlign: 'center', marginBottom: 44}}>
          <Badge text="Step 3 · Uniform Visuals & Note-Taking Pace" color={MINT} />
          <h2 style={{fontSize: 54, fontWeight: 800, marginTop: 22}}>
            200 NCERT topics × 4 languages + Relaxed Pacing
          </h2>
        </div>

        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 40}}>
          {/* Universal SVG Card */}
          <div style={{background: CARD, border: `1.5px solid ${LINE}`, borderRadius: 24, padding: 36}}>
            <div style={{fontSize: 22, color: ACC, fontWeight: 700, marginBottom: 18}}>
              Localized 3-Step Visual for Every Lesson
            </div>
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 14, marginTop: 24}}>
              {[
                {n: '1', l: 'संकल्पना / Concept'},
                {n: '2', l: 'उदाहरण / Example'},
                {n: '3', l: 'मुख्य मुद्दा / Key Idea'},
              ].map((b, i) => (
                <div
                  key={b.n}
                  style={{
                    flex: 1,
                    background: i === 1 ? 'rgba(111,208,162,0.22)' : BG,
                    border: `2px solid ${i === 1 ? MINT : LINE}`,
                    borderRadius: 16,
                    padding: '24px 12px',
                    textAlign: 'center',
                  }}
                >
                  <div
                    style={{
                      width: 44,
                      height: 44,
                      borderRadius: '50%',
                      background: i === 1 ? MINT : LINE,
                      color: i === 1 ? ONACC : INK,
                      fontWeight: 800,
                      fontSize: 22,
                      display: 'grid',
                      placeItems: 'center',
                      margin: '0 auto 12px',
                    }}
                  >
                    {b.n}
                  </div>
                  <div style={{fontSize: 19, fontWeight: 700}}>{b.l}</div>
                </div>
              ))}
            </div>
            <p style={{fontSize: 22, color: MUTE, marginTop: 26}}>
              Works across English, हिन्दी, मराठी &amp; ಕನ್ನಡ — zero blank screens.
            </p>
          </div>

          {/* Normal vs Relaxed */}
          <div style={{background: CARD, border: `1.5px solid ${LINE}`, borderRadius: 24, padding: 36}}>
            <div style={{fontSize: 22, color: MINT, fontWeight: 700, marginBottom: 18}}>
              Student-Friendly Pace Control
            </div>
            <div style={{display: 'inline-flex', borderRadius: 14, overflow: 'hidden', border: `2px solid ${LINE}`, marginBottom: 26}}>
              <div
                style={{
                  padding: '14px 32px',
                  fontSize: 24,
                  fontWeight: 700,
                  background: !relaxed ? ACC : BG,
                  color: !relaxed ? ONACC : INK,
                }}
              >
                Normal
              </div>
              <div
                style={{
                  padding: '14px 32px',
                  fontSize: 24,
                  fontWeight: 700,
                  background: relaxed ? ACC : BG,
                  color: relaxed ? ONACC : INK,
                }}
              >
                Relaxed
              </div>
            </div>
            <p style={{fontSize: 25, lineHeight: 1.5, color: INK}}>
              {relaxed
                ? 'Relaxed keeps natural voice clarity (rate = 1) and inserts 450 ms clause pauses + 1.5 s sentence pauses so students can write notes.'
                : 'No confusing 0.5x or 0.75x robotic slow-motion — just clean, natural speech.'}
            </p>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Scene5Reliability: React.FC = () => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, 18], [0, 1], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(155deg, ${BG}, ${BG2})`,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 90,
        fontFamily: fontStack,
        color: INK,
        opacity: op,
      }}
    >
      <div style={{width: '100%', maxWidth: 1500}}>
        <div style={{textAlign: 'center', marginBottom: 42}}>
          <Badge text="Step 4 · Live Reliability & Production Scale" />
          <h2 style={{fontSize: 54, fontWeight: 800, marginTop: 22}}>
            Holds up off-script. Never hallucinates.
          </h2>
        </div>

        <div style={{display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 28}}>
          <div style={{background: CARD, border: `1.5px solid ${LINE}`, borderTop: `5px solid ${ACC}`, borderRadius: 20, padding: 32}}>
            <div style={{fontSize: 20, color: ACC, fontWeight: 700, marginBottom: 12}}>Off-Script Test</div>
            <div style={{fontSize: 26, fontWeight: 700, marginBottom: 14}}>"Who won yesterday's IPL match?"</div>
            <p style={{fontSize: 22, color: MUTE, lineHeight: 1.45}}>
              PadhaiGuru <b style={{color: MINT}}>refuses honestly</b> instead of inventing answers outside Class 6–10 NCERT.
            </p>
          </div>

          <div style={{background: CARD, border: `1.5px solid ${LINE}`, borderTop: `5px solid ${MINT}`, borderRadius: 20, padding: 32}}>
            <div style={{fontSize: 20, color: MINT, fontWeight: 700, marginBottom: 12}}>Zero-Lag Demo Mode</div>
            <div style={{fontSize: 52, fontWeight: 800, color: MINT, marginBottom: 8}}>25 / 25</div>
            <p style={{fontSize: 22, color: MUTE, lineHeight: 1.45}}>
              Automated pytest checks passing. Browser Google voices = zero paid TTS lag on mobile hotspots.
            </p>
          </div>

          <div style={{background: CARD, border: `1.5px solid ${LINE}`, borderTop: `5px solid ${ACC}`, borderRadius: 20, padding: 32}}>
            <div style={{fontSize: 20, color: ACC, fontWeight: 700, marginBottom: 12}}>Production Scale</div>
            <div style={{fontSize: 52, fontWeight: 800, color: ACC, marginBottom: 8}}>~50 KB</div>
            <p style={{fontSize: 22, color: MUTE, lineHeight: 1.45}}>
              Frontend stays tiny for 2G/3G Android; custom SVGs lazy-load per topic via 10–15 reusable templates.
            </p>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Scene6Outro: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 14}});

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 40%, rgba(244,196,122,0.16), transparent 55%), linear-gradient(155deg, ${BG}, ${BG2})`,
        justifyContent: 'center',
        alignItems: 'center',
        textAlign: 'center',
        padding: 90,
        fontFamily: fontStack,
        color: INK,
      }}
    >
      <div
        style={{
          transform: `scale(${0.92 + s * 0.08})`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 80,
          maxWidth: 1440,
          width: '100%',
          textAlign: 'left',
        }}
      >
        <div style={{flex: 1}}>
          <Img
            src={staticFile('logo.png')}
            style={{width: 112, height: 112, borderRadius: 26, marginBottom: 22, boxShadow: '0 14px 36px rgba(0,0,0,0.45)'}}
          />
          <h1 style={{fontSize: 78, fontWeight: 800, margin: '0 0 16px'}}>
            Padhai<span style={{color: ACC}}>Guru</span>
          </h1>
          <p style={{fontSize: 32, color: MUTE, marginBottom: 32}}>
            Grounded · Visual · Voice-First · Built for Bharat
          </p>
          <div
            style={{
              display: 'inline-block',
              padding: '16px 34px',
              borderRadius: 999,
              background: ACC,
              color: ONACC,
              fontSize: 28,
              fontWeight: 800,
            }}
          >
            https://rizrai-ui.github.io/padhaiguru/
          </div>
        </div>
        <div
          style={{
            background: '#ffffff',
            padding: 28,
            borderRadius: 32,
            border: `8px solid ${ACC}`,
            textAlign: 'center',
            boxShadow: '0 24px 60px rgba(0,0,0,0.5)',
          }}
        >
          <Img src={staticFile('qr.png')} style={{width: 340, height: 340, display: 'block'}} />
          <div style={{color: BG, fontSize: 24, fontWeight: 800, marginTop: 14}}>Scan to Try Live Demo</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const PadhaiGuruDemo120: React.FC = () => {
  return (
    <AbsoluteFill style={{backgroundColor: BG2}}>
      <Audio src={staticFile('audio/bgm.mp3')} volume={0.12} loop />

      <Sequence from={0} durationInFrames={600}>
        <Scene1Hook />
        <Audio src={staticFile('audio/d1.mp3')} />
      </Sequence>

      <Sequence from={600} durationInFrames={540}>
        <Scene2Landing />
        <Audio src={staticFile('audio/d2.mp3')} />
      </Sequence>

      <Sequence from={1140} durationInFrames={810}>
        <Scene3VisualMath />
        <Audio src={staticFile('audio/d3.mp3')} />
      </Sequence>

      <Sequence from={1950} durationInFrames={570}>
        <Scene4All200Relaxed />
        <Audio src={staticFile('audio/d4.mp3')} />
      </Sequence>

      <Sequence from={2520} durationInFrames={600}>
        <Scene5Reliability />
        <Audio src={staticFile('audio/d5.mp3')} />
      </Sequence>

      <Sequence from={3120} durationInFrames={480}>
        <Scene6Outro />
        <Audio src={staticFile('audio/d6.mp3')} />
      </Sequence>
    </AbsoluteFill>
  );
};
