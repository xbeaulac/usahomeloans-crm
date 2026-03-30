export const formatDate = (
  v: string | Date | null | undefined,
  defaultVal: string = ''
): string => {
  if (!v) return defaultVal;
  if (typeof v === 'string') {
    return v.split('T')[0];
  }
  return new Date(v).toLocaleDateString();
};

export const formatTime = (
  v: string | null | undefined,
  defaultVal: string = ''
): string => {
  if (!v) return defaultVal;
  const parts = v.split('T');
  v = parts.length < 2 ? parts[0] : parts[1]; // v is a iso date time split on T will give us date and time parts
  return v.split('.')[0]; // split on . to break off milliseconds part;
};

export const formatMoney = (
  v: number,
): string => {
  return new Intl.NumberFormat(navigator.language, {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(v);
};

export const currencyToNum = (currency: any) => currency ? Number(String(currency)?.replace(/[^0-9.-]+/g, '')) : 0;

export const abbrevMoney = (num: number | string | undefined | null, digits: number) => {
  num = currencyToNum(num);
  const lookup = [
    {value: 1, symbol: ''},
    {value: 1e3, symbol: 'K'},
    {value: 1e6, symbol: 'M'},
    {value: 1e9, symbol: 'B'},
    {value: 1e12, symbol: 'T'},
  ];
  const rx = /\.0+$|(\.[0-9]*[1-9])0+$/;
  const item = lookup.slice().reverse().find(function (item) {
    // @ts-ignore
    return num >= item.value;
  });
  return item && num ? (num / item.value).toFixed(digits).replace(rx, '$1') + item.symbol : 0;
};

export const formatStripIdPrefix = (
  v: string | null | undefined,
  defaultVal: string = ''
): string => {
  if (!v) return defaultVal;
  const r = v.split('_');
  return r.length > 1 ? r[1] : r[0];
};
