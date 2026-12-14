import type { Config } from "tailwindcss";
import { designTokens } from "./src/config/design-tokens";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: designTokens.colors,
      borderRadius: designTokens.radii,
      boxShadow: designTokens.shadows,
      fontSize: designTokens.type,
    },
  },
  plugins: [],
};

export default config;
