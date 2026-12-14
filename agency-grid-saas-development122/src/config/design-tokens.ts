export const designTokens = {
  colors: {
    ink: "#111111",
    paper: "#ffffff",
    soft: "#f7f7f5",
    subtle: "#f0f0ee",
    line: "#e7e7e4",
    muted: "#777873",
    positive: "#507c62",
    negative: "#a45850",
  },
  radii: {
    sm: "0.5rem",
    md: "0.875rem",
    lg: "1.25rem",
    xl: "1.75rem",
    pill: "9999px",
  },
  spacing: {
    section: "7.5rem",
    gutter: "clamp(1.25rem, 4vw, 4.5rem)",
  },
  shadows: {
    card: "0 1px 2px rgba(17,17,17,.04), 0 14px 38px rgba(17,17,17,.045)",
    float: "0 18px 60px rgba(17,17,17,.12)",
  },
  type: {
    display: ["clamp(3.5rem, 8vw, 7.75rem)", { lineHeight: "0.92", letterSpacing: "-0.075em" }],
    title: ["clamp(2.25rem, 4.8vw, 4.5rem)", { lineHeight: "0.98", letterSpacing: "-0.065em" }],
  },
} as const;
