export function formatFieldLabel(field: string | undefined): string {
  if (!field) {
    return "";
  }

  return field
    .replace(/[_-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

export function buildChartTitle(measure: string | undefined, dimension: string | undefined, fallback: string): string {
  if (measure && dimension) {
    return `${formatFieldLabel(measure)} by ${formatFieldLabel(dimension)}`;
  }

  return fallback;
}
