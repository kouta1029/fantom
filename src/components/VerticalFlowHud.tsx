import React from "react";
import {interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";

/**
 * Vertical circulation HUD for the 800-floor cone: cone outline with a
 * central trunk shuttle line (capsule looping vertically) and branch
 * nodes extending left/right at four levels. Staged reveal: cone ->
 * trunk -> branches -> labels. Plate rgba(8,12,18,0.76), text
 * #F1F5F9, base lines #64748B, accent #38BDF8 only, no glow.
 * mode "overlay" (default) sits at right:96 / top:140; mode "full"
 * centres the plate at scale 1.22. Scene-local frame (mounted in a
 * Sequence). No specific figures beyond the 800-floor premise.
 */

// Branch levels (SVG y). Cone: apex (240, 30), base y=500, half-width
// 190 at the base, so the half-width at y is 190 * (y - 30) / 470.
const BRANCH_LEVELS = [150, 260, 370, 470] as const;

// Zone labels staggered down the left slope: [label, x (end-anchored), y].
const ZONE_LABELS = [
  {label: "上層", x: 185, y: 118},
  {label: "中層", x: 112, y: 272},
  {label: "下層", x: 68, y: 432},
] as const;

const TEXT_SHADOW = "0 1px 10px rgba(0, 0, 0, 0.85)";

export const VerticalFlowHud: React.FC<{
  durationInFrames: number;
  mode?: "full" | "overlay";
}> = ({durationInFrames, mode = "overlay"}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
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

  // Staged reveal: cone -> trunk -> branches -> labels.
  const coneDraw = spring({
    frame: Math.max(0, frame - 10),
    fps,
    config: {damping: 200, stiffness: 38, mass: 1},
    durationInFrames: 80,
  });
  const trunkReveal = interpolate(frame, [45, 80], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const branchReveal = (i: number) =>
    interpolate(frame, [80 + i * 16, 112 + i * 16], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  const labelOpacity = interpolate(frame, [145, 180], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Shuttle capsule loops base -> apex -> base on a 240-frame cycle,
  // eased at both ends via a cosine phase.
  const cycle = (frame % 240) / 240;
  const shuttlePhase = 0.5 - 0.5 * Math.cos(cycle * Math.PI * 2);
  const shuttleY = 452 - shuttlePhase * 352;

  const apex = {x: 240, y: 30};
  const baseY = 500;
  const baseHalf = 190;
  const slopeLen = Math.hypot(baseHalf, baseY - apex.y);
  const halfAtY = (y: number) => (baseHalf * (y - apex.y)) / (baseY - apex.y);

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
        width: 640,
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
        VERTICAL FLOW / 800階層の縦動線
      </div>
      <svg width={580} height={520} viewBox="0 0 580 520">
        {/* cone fill + outline */}
        <polygon
          points={`${apex.x},${apex.y} ${apex.x + baseHalf},${baseY} ${
            apex.x - baseHalf
          },${baseY}`}
          fill="rgba(56, 189, 248, 0.07)"
          stroke="none"
          opacity={coneDraw}
        />
        <polyline
          points={`${apex.x - baseHalf},${baseY} ${apex.x},${apex.y} ${
            apex.x + baseHalf
          },${baseY}`}
          fill="none"
          stroke="#F1F5F9"
          strokeWidth={3}
          strokeDasharray={slopeLen * 2}
          strokeDashoffset={slopeLen * 2 * (1 - coneDraw)}
          opacity={0.95}
        />
        <line
          x1={apex.x - baseHalf - 18}
          y1={baseY}
          x2={apex.x + baseHalf + 18}
          y2={baseY}
          stroke="#64748B"
          strokeWidth={2.5}
          opacity={coneDraw}
        />
        {/* zone boundary lines (上層 / 中層 / 下層 thirds) */}
        {[187, 343].map((y) => (
          <line
            key={y}
            x1={apex.x - halfAtY(y)}
            y1={y}
            x2={apex.x + halfAtY(y)}
            y2={y}
            stroke="#64748B"
            strokeWidth={1.25}
            strokeDasharray="7 7"
            opacity={0.65 * coneDraw}
          />
        ))}
        {/* branch lines + node dots, staggered top to bottom */}
        {BRANCH_LEVELS.map((y, i) => {
          const reveal = branchReveal(i);
          const half = halfAtY(y);
          return (
            <g key={y}>
              <line
                x1={apex.x - half * reveal}
                y1={y}
                x2={apex.x + half * reveal}
                y2={y}
                stroke="#64748B"
                strokeWidth={2.5}
                opacity={reveal}
              />
              {[-1, 1].map((side) => (
                <circle
                  key={side}
                  cx={apex.x + side * half}
                  cy={y}
                  r={7}
                  fill="#38BDF8"
                  opacity={reveal}
                />
              ))}
            </g>
          );
        })}
        {/* central trunk shuttle line: twin rails + accent centre */}
        <line
          x1={apex.x - 8}
          y1={baseY}
          x2={apex.x - 8}
          y2={baseY - (baseY - 48) * trunkReveal}
          stroke="#64748B"
          strokeWidth={2}
          opacity={trunkReveal}
        />
        <line
          x1={apex.x + 8}
          y1={baseY}
          x2={apex.x + 8}
          y2={baseY - (baseY - 48) * trunkReveal}
          stroke="#64748B"
          strokeWidth={2}
          opacity={trunkReveal}
        />
        <line
          x1={apex.x}
          y1={baseY}
          x2={apex.x}
          y2={baseY - (baseY - 48) * trunkReveal}
          stroke="#38BDF8"
          strokeWidth={3}
          opacity={0.85 * trunkReveal}
        />
        {/* shuttle capsule riding the trunk */}
        <g opacity={trunkReveal}>
          <rect
            x={apex.x - 13}
            y={shuttleY - 24}
            width={26}
            height={48}
            rx={13}
            fill="rgba(8, 12, 18, 0.92)"
            stroke="#38BDF8"
            strokeWidth={3}
          />
          <line
            x1={apex.x - 6}
            y1={shuttleY - 8}
            x2={apex.x + 6}
            y2={shuttleY - 8}
            stroke="#38BDF8"
            strokeWidth={2.5}
          />
          <line
            x1={apex.x - 6}
            y1={shuttleY + 4}
            x2={apex.x + 6}
            y2={shuttleY + 4}
            stroke="#64748B"
            strokeWidth={2.5}
          />
        </g>
        {/* zone labels down the left slope */}
        {ZONE_LABELS.map((zone) => (
          <text
            key={zone.label}
            x={zone.x}
            y={zone.y}
            textAnchor="end"
            fontSize={25}
            fontWeight={700}
            fill="#CBD5E1"
            opacity={labelOpacity}
            style={{textShadow: TEXT_SHADOW, whiteSpace: "nowrap"}}
          >
            {zone.label}
          </text>
        ))}
        {/* callouts on the right */}
        <g opacity={labelOpacity}>
          <line
            x1={apex.x + 10}
            y1={96}
            x2={428}
            y2={96}
            stroke="#64748B"
            strokeWidth={1.5}
            strokeDasharray="6 6"
          />
          <circle cx={apex.x} cy={96} r={5} fill="#38BDF8" />
          <text
            x={505}
            y={105}
            textAnchor="middle"
            fontSize={24}
            fontWeight={700}
            fill="#F1F5F9"
            style={{textShadow: TEXT_SHADOW, whiteSpace: "nowrap"}}
          >
            幹線シャトル
          </text>
          <line
            x1={apex.x + halfAtY(370) + 10}
            y1={370}
            x2={440}
            y2={370}
            stroke="#64748B"
            strokeWidth={1.5}
            strokeDasharray="6 6"
          />
          <text
            x={505}
            y={379}
            textAnchor="middle"
            fontSize={24}
            fontWeight={700}
            fill="#F1F5F9"
            style={{textShadow: TEXT_SHADOW, whiteSpace: "nowrap"}}
          >
            支線ノード
          </text>
        </g>
      </svg>
      <div
        style={{
          opacity: labelOpacity,
          marginTop: 2,
          fontSize: 22,
          color: "#CBD5E1",
          textShadow: TEXT_SHADOW,
          whiteSpace: "nowrap",
        }}
      >
        幹線で縦に運び、支線で各層へ配る
      </div>
    </div>
  );
};
