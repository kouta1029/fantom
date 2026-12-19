import React from "react";
import {AbsoluteFill} from "remotion";

/**
 * Safe guard rendered when timeline.json marks an asset as "missing",
 * so Studio / rendering never crash on an absent file.
 */
export const PlaceholderAsset: React.FC<{label: string}> = ({label}) => (
  <AbsoluteFill
    style={{
      background:
        "linear-gradient(160deg, #16283f 0%, #274b6d 55%, #7d5a2e 130%)",
      alignItems: "center",
      justifyContent: "center",
      color: "#f5f1e6",
      fontFamily: "Helvetica, Arial, sans-serif",
      letterSpacing: 4,
    }}
  >
    <div style={{fontSize: 54, fontWeight: 700}}>PLACEHOLDER</div>
    <div style={{fontSize: 30, marginTop: 18, opacity: 0.85}}>{label}</div>
  </AbsoluteFill>
);
