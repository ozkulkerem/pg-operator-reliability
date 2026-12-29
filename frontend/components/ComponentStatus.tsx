"use client";

import { useEffect, useState } from "react";
import { api, type ComponentCheck } from "@/lib/api";
import { timeOfDay } from "@/lib/format";
import { useLang, useT } from "@/lib/i18n";

type State = { checks: ComponentCheck[]; apiOk: boolean; apiOutdated: boolean; checkedAt: Date | null };

/** Live up/down state of every layer (polled from /api/components). */
export default function ComponentStatus() {
  const lang = useLang();
  const { GUIDE, TEXT } = useT();
  const C = TEXT.components;
  const [state, setState] = useState<State>({ checks: [], apiOk: true, apiOutdated: false, checkedAt: null });

  useEffect(() => {
    let alive = true;
    const load = () =>
      api
        .components(lang)
        .then((d) => alive && setState({ checks: d.components, apiOk: true, apiOutdated: false, checkedAt: new Date() }))
        // 404 = the API answers but runs code from before this endpoint existed
        .catch((e: Error) => alive && setState((s) => ({ ...s, apiOk: e.message.startsWith("404"), apiOutdated: e.message.startsWith("404"), checkedAt: new Date() })));
    load();
    const timer = setInterval(load, 5000);
    return () => {
      alive = false;
      clearInterval(timer);
    };
  }, [lang]);

  const rows: ComponentCheck[] = [
    { key: "api", ok: state.apiOk, detail: state.apiOutdated ? GUIDE.apiOutdated : state.apiOk ? C.answering : GUIDE.apiDown },
    ...state.checks,
  ].sort((a, b) => (GUIDE.components[a.key]?.layer ?? 9) - (GUIDE.components[b.key]?.layer ?? 9));

  return (
    <div>
      <ul className="divide-y divide-[var(--border)] text-sm">
        {rows.map((c) => (
          <li key={c.key} className="grid grid-cols-[6.5rem_1fr] gap-3 py-2 sm:grid-cols-[6.5rem_18rem_1fr]">
            <span className="font-medium" style={{ color: c.ok ? "var(--good-text)" : "var(--critical)" }}>
              {c.ok ? C.up : C.down}
            </span>
            <span>
              <span className="text-ink-2">{C.layer} {GUIDE.components[c.key]?.layer ?? "?"} · </span>
              {GUIDE.components[c.key]?.label ?? c.key}
            </span>
            <span className="col-span-2 text-ink-2 sm:col-span-1">{c.detail}</span>
          </li>
        ))}
        {(!state.apiOk || state.apiOutdated) && state.checks.length === 0 && (
          <li className="py-2 text-ink-2">{C.othersUnknown}</li>
        )}
      </ul>
      {state.checkedAt && (
        <p className="mt-2 text-xs text-ink-2">{C.lastCheck}: {timeOfDay(state.checkedAt)}</p>
      )}
    </div>
  );
}
