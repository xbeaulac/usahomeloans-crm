export const formatDate = (
  v: string | Date | null | undefined,
  defaultVal: string = ""
): string => {
  if (!v) return defaultVal;
  if (typeof v === "string") {
    return v.split("T")[0];
  }
  return new Date(v).toLocaleDateString();
};

export const formatTime = (
  v: string | null | undefined,
  defaultVal: string = ""
): string => {
  if (!v) return defaultVal;
  const parts = v.split("T");
  v = parts.length < 2 ? parts[0] : parts[1]; // v is a iso date time split on T will give us date and time parts
  return v.split(".")[0]; // split on . to break off milliseconds part;
};

export const formatMoney = (
  v: number | null | undefined,
  defaultVal: string = "0.00"
): string => {
  if (!v) return defaultVal;
  return v.toFixed(2);
};

export const formatStripIdPrefix = (
  v: string | null | undefined,
  defaultVal: string = ""
): string => {
  if (!v) return defaultVal;
  const r = v.split("_");
  return r.length > 1 ? r[1] : r[0];
};
