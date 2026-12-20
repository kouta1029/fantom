import React from "react";
import {interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";

/**
 * Tokyo Bay sea-base overlay for ch01_02 (1:45-2:20) and ch01_05
 * (3:45-4:30): concentric-circle grid (outer ring = ~6 km diameter)
 * centred right-of-frame (cx 1330, cy 560, outer r 330), scale bar and
 * labels on a plate at bottom-left (left:112, bottom:96). Restrained
 * draw-in via spring/interpolate; a very slow ring pulse keeps the
 * tail slack (ch01_05 ~6.6s) alive without neon glow. Mounted inside
 * a scene-length Sequence (scene-local frame). variant="second"
 * (ch01_05) enlarges the rings (outer r 390, centre 1260/500), moves
 * the label plate to bottom-right and stretches the scale bar.
 */
export const TokyoBayOverlayHud: React.FC<{
  durationInFrames: number;
  /** "second" (ch01_05): larger rings + label plate bottom-right, so the
   * repeat appearance does not look identical to ch01_02. */
  variant?: "first" | "second";
}> = ({durationInFrames, variant = "first"}) => {
  const second = variant === "second";
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const draw = spring({
    frame: Math.max(0, frame - 20),
    fps,
    config: {damping: 200, stiffness: 40, mass: 1},
    durationInFrames: 90,
  });
  const opacity = interpolate(
    frame,
    [0, 24, Math.max(25, durationInFrames - 24), durationInFrames],
    [0, 1, 1, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
  );
  // Slow breathing pulse on the outer ring (period ~8s, +-1.5% radius).
  const pulse = 1 + 0.015 * Math.sin((frame / fps) * ((2 * Math.PI) / 8));
  const cx = second ? 1260 : 1330;
  const cy = second ? 500 : 560;
  const radii = second ? [97, 195, 293, 390] : [82, 165, 248, 330];
  const labelOpacity = interpolate(frame, [50, 85], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        opacity,
        pointerEvents: "none",
        fontFamily:
          '"Hiragino Kaku Gothic ProN", "Noto Sans JP", Helvetica, Arial, sans-serif',
      }}
    >
      <svg
        width={1920}
        height={1080}
        viewBox="0 0 1920 1080"
        style={{position: "absolute", inset: 0}}
      >
        {/* crosshair */}
        <line
          x1={cx - 360}
          y1={cy}
          x2={cx + 360}
          y2={cy}
          stroke="#94A3B8"
          strokeWidth={1}
          opacity={0.35 * draw}
        />
        <line
          x1={cx}
          y1={cy - 360}
          x2={cx}
          y2={cy + 360}
          stroke="#94A3B8"
          strokeWidth={1}
          opacity={0.35 * draw}
        />
        {radii.map((r, i) => {
          const rr = r * (i === radii.length - 1 ? pulse : 1);
          const circumference = 2 * Math.PI * rr;
          return (
            <circle
              key={r}
              cx={cx}
              cy={cy}
              r={rr}
              fill="none"
              stroke={i === radii.length - 1 ? "#38BDF8" : "#94A3B8"}
              strokeWidth={i === radii.length - 1 ? 2.5 : 1.25}
              opacity={i === radii.length - 1 ? 0.9 : 0.55}
              strokeDasharray={circumference}
              strokeDashoffset={circumference * (1 - draw)}
              transform={`rotate(-90 ${cx} ${cy})`}
            />
          );
        })}
        <circle cx={cx} cy={cy} r={5} fill="#38BDF8" opacity={draw} />
      </svg>

      {/* labels + scale bar plate, bottom-left */}
      <div
        style={{
          position: "absolute",
          ...(second ? {right: 112} : {left: 112}),
          bottom: second ? 72 : 96,
          opacity: labelOpacity,
          backgroundColor: "rgba(8, 12, 18, 0.76)",
          backdropFilter: "blur(8px)",
          WebkitBackdropFilter: "blur(8px)",
          borderRadius: 6,
          padding: "24px 32px 26px",
          color: "#F1F5F9",
        }}
      >
        <div
          style={{
            fontSize: 30,
            fontWeight: 700,
            letterSpacing: 2,
            textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
            whiteSpace: "nowrap",
          }}
        >
          海上基部：直径 約6 km
        </div>
        <div
          style={{
            fontSize: 26,
            fontWeight: 500,
            marginTop: 8,
            textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
            whiteSpace: "nowrap",
          }}
        >
          高さ：4,000 m（富士山 +224 m）
        </div>
        {/* scale bar: 480px = 6 km */}
        <div style={{marginTop: 22, width: second ? 560 : 480}}>
          <div style={{position: "relative", height: 10}}>
            <div
              style={{
                position: "absolute",
                left: 0,
                right: 0,
                top: 4,
                height: 2,
                backgroundColor: "#94A3B8",
              }}
            />
            {(second ? [0, 280, 560] : [0, 240, 480]).map((x) => (
              <div
                key={x}
                style={{
                  position: "absolute",
                  left: x - 1,
                  top: 0,
                  width: 2,
                  height: 10,
                  backgroundColor: "#F1F5F9",
                }}
              />
            ))}
          </div>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              fontSize: 22,
              marginTop: 6,
              color: "#CBD5E1",
              textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
            }}
          >
            <span>0</span>
            <span>3 km</span>
            <span>6 km</span>
          </div>
        </div>
      </div>
    </div>
  );
};
