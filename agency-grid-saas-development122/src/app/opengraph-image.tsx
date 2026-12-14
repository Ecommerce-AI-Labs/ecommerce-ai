import { ImageResponse } from "next/og";
import { brand } from "@/config/brand";

export const alt = `${brand.name} — ${brand.tagline}`;
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function OpenGraphImage() {
  return new ImageResponse(
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "space-between", position: "relative", padding: "70px 78px", background: "#f8f8f6", color: "#111111", fontFamily: "Arial, sans-serif", overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, display: "flex", flexWrap: "wrap", opacity: .55 }}>
        {Array.from({ length: 84 }, (_, index) => <div key={index} style={{ width: "8.3333%", height: "14.2857%", borderRight: "1px solid rgba(17,17,17,.07)", borderBottom: "1px solid rgba(17,17,17,.07)", background: [0, 13, 28, 55, 70].includes(index) ? "rgba(17,17,17,.045)" : "transparent" }} />)}
      </div>
      <div style={{ position: "relative", display: "flex", alignItems: "center", gap: 15 }}>
        <div style={{ width: 45, height: 45, display: "flex", flexWrap: "wrap", gap: 4 }}>
          {[0, 1, 2, 3].map((item) => <div key={item} style={{ width: 20, height: 20, borderRadius: 4, background: item === 1 || item === 2 ? "rgba(17,17,17,.25)" : "#111111", display: "flex", alignItems: "center", justifyContent: "center" }}>{item === 3 ? <div style={{ width: 8, height: 8, background: "#fff" }} /> : null}</div>)}
        </div>
        <div style={{ display: "flex", fontSize: 24, fontWeight: 700, letterSpacing: "-1.5px" }}>Agency Grid</div>
      </div>
      <div style={{ position: "relative", display: "flex", flexDirection: "column", gap: 24 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 14, letterSpacing: "3px", textTransform: "uppercase", color: "#777873" }}><div style={{ width: 24, height: 1, background: "#777873" }} />Commerce intelligence, in one place</div>
        <div style={{ maxWidth: 940, fontSize: 76, lineHeight: .95, fontWeight: 600, letterSpacing: "-7px" }}>{brand.tagline}</div>
        <div style={{ fontSize: 18, color: "#777873" }}>See the whole picture. Find the signal. Move with certainty.</div>
      </div>
      <div style={{ position: "relative", display: "flex", justifyContent: "space-between", borderTop: "1px solid rgba(17,17,17,.15)", paddingTop: 20, fontSize: 12, color: "#777873" }}><span>{brand.name}</span><span>Intelligence for commerce</span></div>
    </div>,
    { ...size },
  );
}
