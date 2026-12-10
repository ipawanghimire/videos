import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export interface CaptionWord {
  word: string;
  start: number;
  end: number;
  startFrame: number;
  endFrame: number;
}

interface KineticCaptionsProps {
  words: CaptionWord[];
  wordsPerChunk?: number;
}

export const KineticCaptions: React.FC<KineticCaptionsProps> = ({
  words,
  wordsPerChunk = 3,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!words.length) return null;

  const chunks: CaptionWord[][] = [];
  for (let i = 0; i < words.length; i += wordsPerChunk) {
    chunks.push(words.slice(i, i + wordsPerChunk));
  }

  const activeChunk = chunks.find(
    (chunk) => frame >= chunk[0].startFrame && frame <= chunk[chunk.length - 1].endFrame + 8
  );

  if (!activeChunk) return null;

  const enter = spring({
    frame: frame - activeChunk[0].startFrame,
    fps,
    config: { damping: 14, stiffness: 220 },
  });

  const translateY = interpolate(enter, [0, 1], [18, 0]);

  return (
    <div
      style={{
        position: 'absolute',
        left: 72,
        right: 140,
        bottom: 390,
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        gap: 16,
        transform: `translateY(${translateY}px) scale(${0.92 + enter * 0.08})`,
        pointerEvents: 'none',
      }}
    >
      {activeChunk.map((w, idx) => {
        const isCurrent = frame >= w.startFrame && frame <= w.endFrame + 2;
        return (
          <span
            key={`${w.startFrame}-${idx}`}
            style={{
              fontFamily: 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
              fontSize: 66,
              fontWeight: 900,
              letterSpacing: '-0.02em',
              textTransform: 'uppercase',
              color: isCurrent ? '#fde047' : '#ffffff',
              textShadow:
                '0 6px 0 rgba(0,0,0,0.9), 0 0 24px rgba(0,0,0,0.85), 2px 2px 0 #000, -2px -2px 0 #000',
              transform: isCurrent ? 'scale(1.08)' : 'scale(1)',
              display: 'inline-block',
            }}
          >
            {w.word}
          </span>
        );
      })}
    </div>
  );
};
