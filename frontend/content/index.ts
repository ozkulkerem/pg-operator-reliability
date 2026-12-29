// Panel texts in both languages. Turkish (tr.ts, overview.ts) is the source; en.ts has the same shape.
import * as tr from "./tr";
import * as en from "./en";
import { OVERVIEW as OVERVIEW_TR } from "./overview";

export type Lang = "en" | "tr";
export const LANGS: Lang[] = ["en", "tr"];
export const DEFAULT_LANG: Lang = "en";

const TR = { ...tr, OVERVIEW: OVERVIEW_TR };
export type Dict = typeof TR;

export const DICTS: Record<Lang, Dict> = { tr: TR, en };
