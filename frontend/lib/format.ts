const numberFormat = new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 2 });
const oneDecimal = new Intl.NumberFormat("tr-TR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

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
  return d.toLocaleString("tr-TR", { dateStyle: "short", timeStyle: "medium" });
}

export function shortImage(image: string | undefined): string {
  if (!image) return "—";
  return image.split("/").pop() ?? image;
}
