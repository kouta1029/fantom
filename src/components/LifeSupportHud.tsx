import React from "react";
import {interpolate, useCurrentFrame} from "remotion";

/**
 * Life-support HUD: three city-function rows (水・熱・電力 /
 * 生活圏ユニット / 区画隔離・復旧) with simple line glyphs, lighting
 * up in scene thirds. Plate rgba(8,12,18,0.76), text #F1F5F9, base
 * lines #64748B, accent #38BDF8 only, no glow. mode "overlay"
 * (default) sits at right:96 / top:140; mode "full" centres the
 * plate at scale 1.22. Scene-local frame (mounted in a Sequence).
 * No specific figures.
 */
const ROWS = [
  {title: "水・熱・電力", desc: "循環と供給"},
  {title: "生活圏ユニット", desc: "区画ごとの生活基盤"},
  {title: "区画隔離・復旧", desc: "事故時の切り離しと復旧"},
] as const;

const TEXT_SHADOW = "0 1px 10px rgba(0, 0, 0, 0.85)";

/** Line glyph per row in a 72x72 box; accent strengthens as it lights. */
const glyph = (index: number, lit: number) => {
  const accentOpacity = 0.35 + 0.65 * lit;
  if (index === 0) {
    // Droplet outline with a bolt inside (水・熱・電力).
    return (
      <svg width={72} height={72} viewBox="0 0 72 72">
        <path
          d="M 36 7 C 36 7 15 31 15 44 A 21 21 0 0 0 57 44 C 57 31 36 7 36 7 Z"
          fill="none"
          stroke="#64748B"
          strokeWidth={2.5}
        />
        <polyline
          points="40,31 30,48 37,48 33,61"
          fill="none"
          stroke="#38BDF8"
          strokeWidth={3}
          strokeLinecap="round"
          strokeLinejoin="round"
          opacity={accentOpacity}
        />
      </svg>
    );
  }
  if (index === 1) {
    // 3x3 unit grid with the centre cell lit (生活圏ユニット).
    return (
      <svg width={72} height={72} viewBox="0 0 72 72">
        <rect
          x={13}
          y={13}
          width={46}
          height={46}
          fill="none"
          stroke="#64748B"
          strokeWidth={2.5}
        />
        {[28.3, 43.7].map((p) => (
          <g key={p} stroke="#64748B" strokeWidth={1.75}>
            <line x1={p} y1={13} x2={p} y2={59} />
            <line x1={13} y1={p} x2={59} y2={p} />
          </g>
        ))}
        <rect
          x={29.5}
          y={29.5}
          width={13}
          height={13}
          fill="#38BDF8"
          opacity={accentOpacity}
        />
      </svg>
    );
  }
  // Shield split by a dashed segment line (区画隔離・復旧).
  return (
    <svg width={72} height={72} viewBox="0 0 72 72">
      <path
        d="M 36 7 L 58 15 V 35 C 58 51 48 60 36 66 C 24 60 14 51 14 35 V 15 Z"
        fill="none"
        stroke="#64748B"
        strokeWidth={2.5}
      />
      <line
        x1={36}
        y1={16}
        x2={36}
        y2={57}
        stroke="#38BDF8"
        strokeWidth={3}
        strokeDasharray="7 6"
        opacity={accentOpacity}
      />
      <circle cx={25} cy={36} r={3.5} fill="#38BDF8" opacity={accentOpacity} />
      <circle cx={47} cy={36} r={3.5} fill="#64748B" />
    </svg>
  );
};

export const LifeSupportHud: React.FC<{
  durationInFrames: number;
  mode?: "full" | "overlay";
}> = ({durationInFrames, mode = "overlay"}) => {
  const frame = useCurrentFrame();
  const exitStart = Math.max(25, durationInFrames - 24);
  const opacity = interpolate(
    frame,
    [0, 24, exitStart, durationInFrames],
    [0, 1, 1, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
  );
  const slideX = interpolate(
    frame,
    [0, 24, exitStart, durationInFrames],
    [10, 0, 0, 10],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
  );

  // Rows reveal in a quick stagger, then light up across scene thirds.
  const progress = frame / Math.max(1, durationInFrames);
  const rowLit = (i: number) =>
    interpolate(progress, [i / 3, i / 3 + 0.12], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  const rowReveal = (i: number) =>
    interpolate(frame, [18 + i * 20, 48 + i * 20], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  const captionOpacity = interpolate(frame, [80, 115], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        ...(mode === "full"
          ? {
              left: "50%",
              top: "50%",
              transform: "translate(-50%, -50%) scale(1.22)",
            }
          : {
              right: 96,
              top: 140,
              transform: `translateX(${slideX}px)`,
            }),
        width: 700,
        opacity,
        pointerEvents: "none",
        backgroundColor: "rgba(8, 12, 18, 0.76)",
        backdropFilter: "blur(8px)",
        WebkitBackdropFilter: "blur(8px)",
        borderRadius: 6,
        padding: "26px 30px 24px",
        color: "#F1F5F9",
        fontFamily:
          '"Hiragino Kaku Gothic ProN", "Noto Sans JP", Helvetica, Arial, sans-serif',
      }}
    >
      <div
        style={{
          fontSize: 24,
          fontWeight: 700,
          letterSpacing: 3,
          color: "#e8c98a",
          textShadow: TEXT_SHADOW,
          whiteSpace: "nowrap",
        }}
      >
        LIFE SUPPORT / 都市機能の循環
      </div>
      <div style={{marginTop: 20}}>
        {ROWS.map((row, i) => {
          const lit = rowLit(i);
          const reveal = rowReveal(i);
          return (
            <div
              key={row.title}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 22,
                marginTop: i === 0 ? 0 : 16,
                padding: "18px 22px",
                borderRadius: 6,
                border: `1px solid rgba(100, 116, 139, ${0.35 + 0.45 * lit})`,
                backgroundColor: `rgba(56, 189, 248, ${0.03 + 0.1 * lit})`,
                opacity: reveal * (0.42 + 0.58 * lit),
                transform: `translateX(${(1 - reveal) * 14}px)`,
              }}
            >
              <div style={{flexShrink: 0, lineHeight: 0}}>{glyph(i, lit)}</div>
              <div style={{flex: 1, minWidth: 0}}>
                <div
                  style={{
                    fontSize: 31,
                    fontWeight: 700,
                    textShadow: TEXT_SHADOW,
                    whiteSpace: "nowrap",
                  }}
                >
                  {row.title}
                </div>
                <div
                  style={{
                    marginTop: 4,
                    fontSize: 24,
                    color: "#CBD5E1",
                    textShadow: TEXT_SHADOW,
                    whiteSpace: "nowrap",
                  }}
                >
                  {row.desc}
                </div>
              </div>
              <div
                style={{
                  flexShrink: 0,
                  width: 14,
                  height: 14,
                  borderRadius: "50%",
                  border: "2px solid #38BDF8",
                  backgroundColor: `rgba(56, 189, 248, ${lit})`,
                }}
              />
            </div>
          );
        })}
      </div>
      <div
        style={{
          opacity: captionOpacity,
          marginTop: 18,
          fontSize: 22,
          color: "#CBD5E1",
          textShadow: TEXT_SHADOW,
          whiteSpace: "nowrap",
        }}
      >
        都市機能を区画ごとに支え、切り離せる
      </div>
    </div>
  );
};
