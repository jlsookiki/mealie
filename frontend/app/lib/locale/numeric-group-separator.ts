/** The grouping separator ("," in en-US) that `Intl` uses for a locale. */
export function numericGroupSeparator(locale: string): string {
  try {
    return new Intl.NumberFormat(locale).formatToParts(10000).find(p => p.type === "group")?.value ?? ",";
  }
  catch {
    return ",";
  }
}
