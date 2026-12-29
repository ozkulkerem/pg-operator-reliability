"use client";

// Panel language: English by default, Turkish on request. The choice is kept in localStorage, so it
// survives reloads; the server always renders English and the client switches after hydration.
import { useSyncExternalStore } from "react";
import { DEFAULT_LANG, DICTS, LANGS, type Dict, type Lang } from "@/content";
import { setFormatLang } from "@/lib/format";

const KEY = "pgrel-lang";
const listeners = new Set<() => void>();

function read(): Lang {
  try {
    const v = window.localStorage.getItem(KEY);
    return LANGS.includes(v as Lang) ? (v as Lang) : DEFAULT_LANG;
  } catch {
    return DEFAULT_LANG;
  }
}

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  const onStorage = (e: StorageEvent) => e.key === KEY && listener();
  window.addEventListener("storage", onStorage);
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", onStorage);
  };
}

export function setLang(lang: Lang): void {
  try {
    window.localStorage.setItem(KEY, lang);
  } catch {
    /* private mode: the choice lasts until reload */
  }
  document.documentElement.lang = lang;
  listeners.forEach((l) => l());
}

export function useLang(): Lang {
  const lang = useSyncExternalStore(subscribe, read, () => DEFAULT_LANG);
  setFormatLang(lang);
  return lang;
}

/** All texts of the current language. */
export function useT(): Dict {
  return DICTS[useLang()];
}

export function LangSwitch() {
  const lang = useLang();
  const T = DICTS[lang];
  return (
    <div className="flex overflow-hidden rounded-md border border-[var(--border)] text-xs" role="group" aria-label={T.NAV.language}>
      {LANGS.map((l) => (
        <button
          key={l}
          type="button"
          onClick={() => setLang(l)}
          aria-pressed={l === lang}
          className={`px-2 py-0.5 ${l === lang ? "bg-ink text-surface" : "text-ink-2 hover:text-ink"}`}
        >
          {l.toUpperCase()}
        </button>
      ))}
    </div>
  );
}
