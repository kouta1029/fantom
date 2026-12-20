import React from "react";
import {interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";
import type {HudMode} from "../types/timeline";

/**
 * Conical cross-section HUD for ch02_01..03 (5:00-7:30): SVG cone
 * silhouette (height 4,000 m, base diameter ~6 km, slope ~53 deg =
 * atan(4000/3000)) on a plate at right (right:96, top:150, 620px wide).
 * Load-path lines run down both slopes toward the base, animated with
 * a slow dash flow; phase emphasis: 1 = silhouette/labels build-up,
 * 2 = load path, 3 = sea base / caisson ticks under the base line.
 * Plate rgba(8,12,18,0.76), text #F1F5F9, base lines #64748B, accent
 * #38BDF8 only, no glow. Window-local frame (mounted in a Sequence
 * spanning its hudWindow). mode "full" centres the plate at 1.22x over
 * a darkened background (backdrop rendered by DiagramWindows);
 * "overlay" is the right-side plate with a 10px entry/exit slide.
 */
export const ConicalSectionHud: React.FC<{
  durationInFrames: number;
  phase?: 1 | 2 | 3;
  mode?: HudMode;
}> = ({durationInFrames, phase = 1, mode = "overlay"}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const draw = spring({
    frame: Math.max(0, frame - 15),
    fps,
    config: {damping: 200, stiffness: 38, mass: 1},
    durationInFrames: 100,
  });
  const opacity = interpolate(
    frame,
    [0, 24, Math.max(25, durationInFrames - 24), durationInFrames],
    [0, 1, 1, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
  );
  // Overlay entry/exit slide (~10px); full mode stays centred.
  const slideX =
    mode === "overlay"
      ? interpolate(
          frame,
          [0, 24, Math.max(25, durationInFrames - 24), durationInFrames],
          [10, 0, 0, 10],
          {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
        )
      : 0;
  const labelOpacity = interpolate(frame, [55, 95], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  // Slow dash flow along the load lines (down-slope direction).
  const flow = -((frame * 1.1) % 48);

  // Cone geometry inside a 560x600 viewBox: apex (280,40), base y=520,
  // base half-width 240 (diameter 6 km vs height 4 km -> slope 53.1 deg
  // at true aspect; drawn slightly compressed vertically to fit plate).
  const apex = {x: 280, y: 40};
  const baseL = {x: 40, y: 520};
  const baseR = {x: 520, y: 520};
  const slopeLen = Math.hypot(baseL.x - apex.x, baseL.y - apex.y);
  const loadOpacity = phase === 2 ? 1 : 0.55;
  const baseAccent = phase === 3 ? "#38BDF8" : "#64748B";

  const loadLine = (t: number, side: 1 | -1) => {
    // Line parallel to the slope, inset toward the centre axis.
    const inset = 34 * t;
    const x1 = apex.x + side * inset * 0.45;
    const y1 = apex.y + 70 + t * 60;
    const x2 = (side < 0 ? baseL.x : baseR.x) - side * inset;
    const y2 = 520;
    return (
      <line
        key={`${side}-${t}`}
        x1={x1}
        y1={y1}
        x2={x2}
        y2={y2}
        stroke="#38BDF8"
        strokeWidth={2.5}
        strokeDasharray="16 32"
        strokeDashoffset={flow}
        opacity={loadOpacity * draw}
      />
    );
  };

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
          : {right: 96, top: 150, transform: `translateX(${slideX}px)`}),
        width: 620,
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
          textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
        }}
      >
        SECTION / 断面模式図
      </div>
      <svg width={560} height={600} viewBox="0 0 560 600">
        {/* centre axis */}
        <line
          x1={apex.x}
          y1={20}
          x2={apex.x}
          y2={545}
          stroke="#64748B"
          strokeWidth={1}
          strokeDasharray="6 8"
          opacity={0.6 * draw}
        />
        {/* cone silhouette */}
        <polygon
          points={`${apex.x},${apex.y} ${baseR.x},${baseR.y} ${baseL.x},${baseL.y}`}
          fill="rgba(56, 189, 248, 0.07)"
          stroke="none"
          opacity={draw}
        />
        <polyline
          points={`${baseL.x},${baseL.y} ${apex.x},${apex.y} ${baseR.x},${baseR.y}`}
          fill="none"
          stroke="#F1F5F9"
          strokeWidth={3}
          strokeDasharray={slopeLen * 2}
          strokeDashoffset={slopeLen * 2 * (1 - draw)}
          opacity={0.95}
        />
        {/* horizontal floor lines, narrowing with height */}
        {[0.25, 0.5, 0.75].map((t) => {
          const y = apex.y + (baseL.y - apex.y) * t;
          const half = (baseR.x - baseL.x) / 2 * t;
          return (
            <line
              key={t}
              x1={apex.x - half}
              y1={y}
              x2={apex.x + half}
              y2={y}
              stroke="#64748B"
              strokeWidth={1.25}
              opacity={0.7 * draw}
            />
          );
        })}
        {/* load-path lines down both slopes */}
        {[0, 1, 2].map((t) => loadLine(t, -1))}
        {[0, 1, 2].map((t) => loadLine(t, 1))}
        {/* sea base line + caisson ticks */}
        <line
          x1={16}
          y1={520}
          x2={544}
          y2={520}
          stroke={baseAccent}
          strokeWidth={phase === 3 ? 4 : 2.5}
          opacity={draw}
        />
        {[70, 150, 230, 330, 410, 490].map((x) => (
          <g key={x} opacity={(phase === 3 ? 1 : 0.45) * draw}>
            <line x1={x} y1={520} x2={x} y2={556} stroke={baseAccent} strokeWidth={3} />
            <line x1={x - 12} y1={556} x2={x + 12} y2={556} stroke={baseAccent} strokeWidth={3} />
          </g>
        ))}
        {/* slope angle arc at left base */}
        <path
          d="M 118 520 A 78 78 0 0 0 87 458"
          fill="none"
          stroke="#38BDF8"
          strokeWidth={2.5}
          opacity={labelOpacity}
        />
      </svg>
      <div
        style={{
          opacity: labelOpacity,
          display: "flex",
          justifyContent: "space-between",
          fontSize: 26,
          fontWeight: 600,
          textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
          whiteSpace: "nowrap",
        }}
      >
        <span>高さ 4,000 m</span>
        <span>傾斜 約53°</span>
        <span>基部 直径 約6 km</span>
      </div>
      <div
        style={{
          opacity: labelOpacity,
          marginTop: 8,
          fontSize: 22,
          color: "#CBD5E1",
          textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
          whiteSpace: "nowrap",
        }}
      >
        {phase === 1
          ? "円錐シルエット：重さと風への回答"
          : phase === 2
            ? "荷重は斜めの骨組みを伝って基部へ"
            : "海上基部：ケーソン／杭の模式断面"}
      </div>
    </div>
  );
};
