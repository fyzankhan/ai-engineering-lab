"use client";

import { Moon, Sun } from "lucide-react";
import { useEffect, useState } from "react";

const STORAGE_KEY = "rag-lab-theme";

export function ThemeToggle() {
  const [light, setLight] = useState(false);
  useEffect(() => {
    const saved = window.localStorage.getItem(STORAGE_KEY);
    const useLight = saved ? saved === "light" : window.matchMedia("(prefers-color-scheme: light)").matches;
    document.documentElement.classList.toggle("light", useLight);
    setLight(useLight);
  }, []);
  const toggle = () => {
    const next = !light;
    document.documentElement.classList.toggle("light", next);
    window.localStorage.setItem(STORAGE_KEY, next ? "light" : "dark");
    setLight(next);
  };
  return <button type="button" onClick={toggle} className="mt-6 flex w-full items-center justify-center rounded-lg border border-slate-800 p-2 text-slate-400 hover:bg-slate-800 hover:text-slate-100" aria-label={light ? "Switch to dark mode" : "Switch to light mode"} title={light ? "Switch to dark mode" : "Switch to light mode"}>{light ? <Moon size={17} /> : <Sun size={17} />}</button>;
}

