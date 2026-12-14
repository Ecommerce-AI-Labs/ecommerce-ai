"use client";

import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";

export function ThemeToggle() {
  const [light, setLight] = useState(false);

  useEffect(() => {
    try {
      const saved = localStorage.getItem("agencygrid-theme");
      const prefersLight = window.matchMedia("(prefers-color-scheme: light)").matches;
      const nextLight = saved ? saved === "light" : prefersLight;
      setLight(nextLight);
      document.documentElement.dataset.theme = nextLight ? "light" : "dark";
    } catch {
      document.documentElement.dataset.theme = "dark";
    }
  }, []);

  function toggle() {
    const nextLight = !light;
    setLight(nextLight);
    document.documentElement.dataset.theme = nextLight ? "light" : "dark";
    try { localStorage.setItem("agencygrid-theme", nextLight ? "light" : "dark"); } catch { /* Theme remains active for this session. */ }
  }

  return <button type="button" className="theme-toggle" onClick={toggle} aria-label={`Switch to ${light ? "dark" : "light"} mode`} aria-pressed={light} title={`Switch to ${light ? "dark" : "light"} mode`}>{light ? <Sun size={16}/> : <Moon size={16}/>}<span className="sr-only">{light ? "Light mode" : "Dark mode"}</span></button>;
}
