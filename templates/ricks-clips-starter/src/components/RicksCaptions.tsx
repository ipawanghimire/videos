import React, { useMemo } from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export interface CaptionWord {
  word: string;
  start: number;
  end: number;
  startFrame: number;
  endFrame: number;
}

/**
 * Exact Ricks Clips Caption Spec:
 * - 1-2 short words per beat (sentence case, NEVER ALL CAPS)
 * - Pure white #FFFFFF bold rounded sans-serif + crisp heavy black outline & subtle drop shadow
 * - Centered horizontally at ~70% frame height (bottom: 560px at 1080x1920)
 * - Subtle 3-frame micro-pop on entry
 */
export const RicksCaptions: React.FC<{ words: CaptionWord[] }> = ({ words }) => {
  const frame = useCurrentFrame();
  const { fps, height } = useVideoConfig();
  const scaleFactor = height / 1920;

  const chunks = useMemo(() => {
    const out: CaptionWord[][] = [];
    let i = 0;
    while (i < words.length) {
      const w1 = words[i];
      const w2 = words[i + 1];
      // Pair two short words if combined length <= 13 chars and neither ends a sentence
      if (
        w2 &&
        !/[.!?,]$/.test(w1.word) &&
        w1.word.length + 1 + w2.word.length <= 13 &&
        w2.startFrame - w1.endFrame <= 6
      ) {
        out.push([w1, w2]);
        i += 2;
      } else {
        out.push([w1]);
        i += 1;
      }
    }
    return out;
  }, [words]);

  const active = chunks.find(
    (c) => frame >= c[0].startFrame && frame <= c[c.length - 1].endFrame + 4
  );

  if (!active) return null;

  const enter = spring({
    frame: Math.max(0, frame - active[0].startFrame),
    fps,
    config: { damping: 18, stiffness: 320 },
  });
  const popScale = interpolate(enter, [0, 1], [0.93, 1.0]);
  const text = active.map((w) => w.word).join(' ');

  return (
    <div
      style={{
        position: 'absolute',
        left: 60 * scaleFactor,
        right: 60 * scaleFactor,
        bottom: 560 * scaleFactor,
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        pointerEvents: 'none',
        transform: `scale(${popScale})`,
      }}
    >
      <span
        style={{
          fontFamily: '"Avenir Next", "Montserrat", "Poppins", -apple-system, BlinkMacSystemFont, sans-serif',
          fontSize: 64 * scaleFactor,
          fontWeight: 900,
          letterSpacing: '-0.02em',
          color: '#FFFFFF',
          textAlign: 'center',
          lineHeight: 1.1,
          WebkitTextStroke: `${12 * scaleFactor}px #0B0A0C`,
          paintOrder: 'stroke fill',
          textShadow: `0 ${5 * scaleFactor}px ${14 * scaleFactor}px rgba(0, 0, 0, 0.72)`,
        }}
      >
        {text}
      </span>
    </div>
  );
};
