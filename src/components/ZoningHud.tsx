import React from "react";
import {interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";
import type {HudMode} from "../types/timeline";

/**
 * 800-floor vertical zoning HUD for ch02_04..05 (7:30-9:25): cone
 * section split into three bands (下層 港湾・インフラ / 中層 業務・居住
 * / 上層 雲海・低気圧・低温) with an altitude scale (0 / 2,000 /
 * 3,776 / 4,000 m; 3,776 m = Mt. Fuji summit). Bands light up in
 * stages over the scene; altitude ticks are true to scale. Plate at
 * right (right:96, top:130, 640px wide), rgba(8,12,18,0.76), text
 * #F1F5F9, base lines #64748B, accent #38BDF8 only, no glow.
 * No unverified pressure/temperature figures. Window-local frame;
 * shown only in short overlay windows (clouds-scene peak), never
 * always-on. Exit is opacity + 10px slide.
 */
const BANDS = [
  {label: "上層", desc: "雲海・低気圧・低温", from: 0.68, to: 1.0},
  {label: "中層", desc: "業務・居住", from: 0.34, to: 0.68},
  {label: "下層", desc: "港湾・インフラ", from: 0.0, to: 0.34},
] as const;

const TICKS = [
  {m: 4000, label: "4,000 m"},
  {m: 3776, label: "3,776 m 富士山"},
  {m: 2000, label: "2,000 m"},
  {m: 0, label: "0 m"},
] as const;

export const ZoningHud: React.FC<{
  durationInFrames: number;
  mode?: HudMode;
}> = ({durationInFrames, mode = "overlay"}) => {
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
  const slideX =
    mode === "overlay"
      ? interpolate(
          frame,
          [0, 24, Math.max(25, durationInFrames - 24), durationInFrames],
          [10, 0, 0, 10],
          {extrapolateLeft: "clamp", extrapolateRight: "clamp"},
        )
      : 0;
  // Bands light bottom -> top across the window thirds.
  const progress = frame / Math.max(1, durationInFrames);
  const bandLit = (i: number) =>
    interpolate(progress, [i / 3, i / 3 + 0.12], [0.25, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });

  // Cone in a 300x560 box at x offset 30: apex (180,20), base y=540,
  // base half-width 150. Altitude fraction f -> y = 540 - f*520.
  const yOf = (f: number) => 540 - f * 520;
  const halfAt = (f: number) => 150 * (1 - f) + 6;
  const bandPoints = (from: number, to: number) =>
    [
      `${180 - halfAt(to)},${yOf(to)}`,
      `${180 + halfAt(to)},${yOf(to)}`,
      `${180 + halfAt(from)},${yOf(from)}`,
      `${180 - halfAt(from)},${yOf(from)}`,
    ].join(" ");

  return (
    <div
      style={{
        position: "absolute",
        ...(mode === "full"
          ? {
              left: "50%",
              top: "50%",
              transform: "translate(-50%, -50%) scale(1.18)",
            }
          : {right: 96, top: 130, transform: `translateX(${slideX}px)`}),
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
          textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
        }}
      >
        ZONING / 800階層の縦断面
      </div>
      <div style={{display: "flex", alignItems: "flex-start"}}>
        <svg width={360} height={580} viewBox="0 0 360 580">
          {BANDS.map((band, i) => {
            // i=0 is top band; lighting order is bottom first.
            const lit = bandLit(BANDS.length - 1 - i);
            return (
              <polygon
                key={band.label}
                points={bandPoints(band.from, band.to)}
                fill={`rgba(56, 189, 248, ${0.05 + 0.16 * lit})`}
                stroke="#64748B"
                strokeWidth={1.5}
                opacity={draw}
              />
            );
          })}
          <polyline
            points={`30,540 180,20 330,540`}
            fill="none"
            stroke="#F1F5F9"
            strokeWidth={3}
            opacity={0.95 * draw}
          />
          <line
            x1={14}
            y1={540}
            x2={346}
            y2={540}
            stroke="#64748B"
            strokeWidth={2.5}
            opacity={draw}
          />
          {TICKS.map((tick) => {
            const y = yOf(tick.m / 4000);
            const fuji = tick.m === 3776;
            return (
              <g key={tick.m} opacity={draw}>
                <line
                  x1={180 - halfAt(tick.m / 4000) - 14}
                  y1={y}
                  x2={180 + halfAt(tick.m / 4000) + 14}
                  y2={y}
                  stroke={fuji ? "#38BDF8" : "#64748B"}
                  strokeWidth={fuji ? 2.5 : 1.25}
                  strokeDasharray={fuji ? "8 6" : undefined}
                />
              </g>
            );
          })}
        </svg>
        <div style={{flex: 1, paddingTop: 6}}>
          {TICKS.map((tick) => (
            <div
              key={tick.m}
              style={{
                height: tick.m === 4000 ? 58 : tick.m === 3776 ? 190 : 215,
                fontSize: 23,
                fontWeight: tick.m === 3776 ? 700 : 500,
                color: tick.m === 3776 ? "#38BDF8" : "#CBD5E1",
                textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
                whiteSpace: "nowrap",
              }}
            >
              {tick.label}
            </div>
          ))}
        </div>
      </div>
      <div style={{marginTop: 4}}>
        {[...BANDS].reverse().map((band, i) => (
          <div
            key={band.label}
            style={{
              display: "flex",
              gap: 18,
              alignItems: "baseline",
              marginTop: i === 0 ? 0 : 8,
              opacity: 0.45 + 0.55 * bandLit(i),
              textShadow: "0 1px 10px rgba(0, 0, 0, 0.85)",
              whiteSpace: "nowrap",
            }}
          >
            <span style={{fontSize: 27, fontWeight: 700, color: "#38BDF8"}}>
              {band.label}
            </span>
            <span style={{fontSize: 25, fontWeight: 500}}>{band.desc}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
