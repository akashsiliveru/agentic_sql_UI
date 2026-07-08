import type { ResultRow } from "../types/api";

export function formatValue(value: unknown): string {
  if (value === null || value === undefined) {
    return "—";
  }

  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }

  if (typeof value === "number") {
    return new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(value);
  }

  if (typeof value === "string") {
    if (looksLikeDate(value)) {
      return new Date(value).toLocaleDateString(undefined, {
        year: "numeric",
        month: "short",
        day: "numeric",
      });
    }

    return value;
  }

  return String(value);
}

export function formatFieldLabel(field: string): string {
  return field
    .replace(/([a-z])([A-Z])/g, "$1 $2")
    .replace(/[_-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

export function getPrimaryTitle(row: ResultRow): string {
  const candidates = [
  "name",
  "title",
  "label",
  "displayName",

  "customer",
  "customerName",

  "supplier",
  "supplierName",

  "vendor",
  "vendorName",

  "party",
  "partyName",

  "company",
  "companyName",

  "ledger",
  "ledgerName",

  "employee",
  "employeeName",

  "student",
  "studentName",

  "item",
  "itemName",
];

  for (const candidate of candidates) {
    const value = row[candidate];
    if (typeof value === "string" && value.trim()) {
      return value;
    }
  }

  const firstStringValue = Object.entries(row).find(([field, value]) => !isInternalField(field) && typeof value === "string" && value.trim());
  return firstStringValue?.[1] ? String(firstStringValue[1]) : "Record Details";
}

export function inferEntityBadge(row: ResultRow): string | null {
  const keys = Object.keys(row).map((field) => field.toLowerCase());

  const entityMappings: Array<{ keywords: string[]; label: string }> = [
    { keywords: ["customer"], label: "Customer" },
    { keywords: ["supplier"], label: "Supplier" },
    { keywords: ["vendor"], label: "Vendor" },
    { keywords: ["company"], label: "Company" },
    { keywords: ["ledger"], label: "Ledger" },
    { keywords: ["party"], label: "Party" },
    { keywords: ["employee"], label: "Employee" },
    { keywords: ["student"], label: "Student" },
    { keywords: ["item", "product"], label: "Item" },
    { keywords: ["invoice"], label: "Invoice" },
  ];

  for (const { keywords, label } of entityMappings) {
    if (keywords.some((keyword) => keys.some((field) => field.includes(keyword)))) {
      return label;
    }
  }

  return null;
}

export function isInternalField(field: string): boolean {
  const normalized = field.toLowerCase();
  return [
    "id",
    "_id",
    "__typename",
    "payload",
    "fill",
    "color",
    "stroke",
    "cx",
    "cy",
    "x",
    "y",
    "width",
    "height",
    "radius",
    "innerRadius",
    "outerRadius",
    "valueformatter",
    "onclick",
    "onmouseenter",
    "onmouseleave",
    "style",
    "props",
  ].includes(normalized) || /^(__|payload|on(click|mouse|touch|pointer)|.*props)$/i.test(field);
}

function looksLikeDate(value: string): boolean {
  return /^\d{4}-\d{2}-\d{2}/.test(value);
}
