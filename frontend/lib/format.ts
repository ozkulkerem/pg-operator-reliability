import type { Lang } from "@/content";

// Number and date format follow the panel language (set by lib/i18n.tsx on every render).
const LOCALES: Record<Lang, string> = { en: "en-GB", tr: "tr-TR" };
let locale = LOCALES.en;
let numberFormat = new Intl.NumberFormat(locale, { maximumFractionDigits: 2 });
let oneDecimal = new Intl.NumberFormat(locale, { minimumFractionDigits: 1, maximumFractionDigits: 1 });

export function setFormatLang(lang: Lang): void {
  if (LOCALES[lang] === locale) return;
  locale = LOCALES[lang];
  numberFormat = new Intl.NumberFormat(locale, { maximumFractionDigits: 2 });
  oneDecimal = new Intl.NumberFormat(locale, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
}

export function seconds(value: number | null | undefined, digits: 1 | 2 = 1): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return `${digits === 1 ? oneDecimal.format(value) : numberFormat.format(value)} s`;
}

export function count(value: number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  return numberFormat.format(value);
}

export function dateTime(value: string | null | undefined): string {
  if (!value) return "—";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleString(locale, { dateStyle: "short", timeStyle: "medium" });
}

export function shortImage(image: string | undefined): string {
  if (!image) return "—";
  return image.split("/").pop() ?? image;
}

export function decimal(value: number, maxDigits: number): string {
  return value.toLocaleString(locale, { maximumFractionDigits: maxDigits });
}

export function timeOfDay(value: Date): string {
  return value.toLocaleTimeString(locale);
}
