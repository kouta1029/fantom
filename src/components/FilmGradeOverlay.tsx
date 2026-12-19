import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";

/**
 * Vignette + fine film grain. Grain is an SVG feTurbulence whose seed is
 * derived from the current frame, so it is deterministic per frame and
 * renders identically in Studio and in the final render (no CSS animation).
 */
export const FilmGradeOverlay: React.FC<{
  vignetteStrength?: number;
  grainOpacity?: number;
}> = ({vignetteStrength = 0.3, grainOpacity = 0.04}) => {
  const frame = useCurrentFrame();
  const seed = (frame * 37) % 997;
  const grainSvg =
    `<svg xmlns='http://www.w3.org/2000/svg' width='480' height='270'>` +
    `<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' ` +
    `numOctaves='2' seed='${seed}' stitchTiles='stitch'/>` +
    `<feColorMatrix type='saturate' values='0'/></filter>` +
    `<rect width='100%' height='100%' filter='url(%23n)'/></svg>`;
  const grainUrl = `url("data:image/svg+xml,${encodeURIComponent(grainSvg)}")`;

  return (
    <AbsoluteFill style={{pointerEvents: "none"}}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 52%, rgba(0,0,0,${vignetteStrength}) 100%)`,
        }}
      />
      <AbsoluteFill
        style={{
          backgroundImage: grainUrl,
          backgroundSize: "960px 540px",
          opacity: grainOpacity,
          mixBlendMode: "overlay",
        }}
      />
    </AbsoluteFill>
  );
};
