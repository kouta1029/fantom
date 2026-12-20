import React from "react";
import {interpolate, useCurrentFrame} from "remotion";

const NODES = [
  {label: "1980s後半", text: "東京一極集中・臨海部開発の議論"},
  {label: "1989–1995頃", text: "高さ1,000m超の超々高層構想が相次ぐ"},
  {
    label: "X-Seed 4000",
    text: "高さ4,000m / 800階層 / 50万〜100万人",
  },
] as const;

/**
 * Minimal horizontal timeline bar for ch01_03 (2:20-3:00 in the full
 * video). Bottom-centred plate (bottom:120px, maxWidth:1440px), three
 * nodes; the active node (#38BDF8, no glow) advances across scene
 * thirds. Mounted inside a scene-length Sequence, so useCurrentFrame()
 * is scene-local.
 */
export const TimelineHud: React.FC<{durationInFrames: number}> = ({
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const progress = Math.min(1, frame / Math.max(1, durationInFrames));
  const active = Math.min(2, Math.floor(progress * 3));
  const opacity = interpolate(
    frame,
    [0, 24, Math.max(25, durationInFrames - 24), durationInFrames],
    [0, 1, 1, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
  );
  const lineProgress = interpolate(progress, [0, 1], [0.04, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        bottom: 120,
        left: "50%",
        transform: "translateX(-50%)",
        width: 1440,
        maxWidth: 1440,
        opacity,
        backgroundColor: "rgba(8, 12, 18, 0.76)",
        backdropFilter: "blur(8px)",
        WebkitBackdropFilter: "blur(8px)",
        borderRadius: 6,
        padding: "30px 44px 34px",
        color: "#F1F5F9",
        fontFamily:
          '"Hiragino Kaku Gothic ProN", "Noto Sans JP", Helvetica, Arial, sans-serif',
        pointerEvents: "none",
      }}
    >
      <div style={{position: "relative", height: 3, margin: "10px 8px 26px"}}>
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: "#64748B",
            opacity: 0.55,
          }}
        />
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            height: "100%",
            width: `${lineProgress * 100}%`,
            backgroundColor: "#38BDF8",
          }}
        />
        {NODES.map((node, i) => (
          <div
            key={node.label}
            style={{
              position: "absolute",
              left: `${(i / (NODES.length - 1)) * 100}%`,
              top: "50%",
              width: i === active ? 18 : 13,
              height: i === active ? 18 : 13,
              borderRadius: "50%",
              transform: "translate(-50%, -50%)",
              backgroundColor: i <= active ? "#38BDF8" : "#64748B",
              border: "2px solid rgba(8, 12, 18, 0.9)",
            }}
          />
        ))}
      </div>
      <div style={{display: "flex", justifyContent: "space-between"}}>
        {NODES.map((node, i) => (
          <div
            key={node.label}
            style={{
              width: "31%",
              textAlign: i === 0 ? "left" : i === 1 ? "center" : "right",
              opacity: i === active ? 1 : 0.62,
            }}
          >
            <div
              style={{
                fontSize: 30,
                fontWeight: 700,
                letterSpacing: 2,
                color: i === active ? "#38BDF8" : "#F1F5F9",
                textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
                whiteSpace: "nowrap",
              }}
            >
              {node.label}
            </div>
            <div
              style={{
                fontSize: 22,
                fontWeight: 500,
                marginTop: 8,
                lineHeight: 1.45,
                whiteSpace: "nowrap",
                textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
              }}
            >
              {node.text}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
