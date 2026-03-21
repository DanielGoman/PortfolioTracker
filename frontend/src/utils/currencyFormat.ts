/**
 * Portfolio fiat: USD + ILA (agorot in storage). Display shekels via formatIls (ILS = ILA/100).
 * Use `currencyDisplay: 'symbol'` (₪, $) in the UI instead of three-letter codes.
 */

export function normalizeCurrencyCode(code: string): string {
  const u = (code || '').trim().toUpperCase();
  if (u === 'NIS' || u === 'ILR') return 'ILS';
  return u;
}

/** Short symbol for quote-currency pill (not API codes). */
export function displayQuoteCurrency(code: string): string {
  const c = (code || 'USD').trim().toUpperCase();
  if (c === 'ILS' || c === 'ILA') return '₪';
  if (c === 'USD') return '$';
  return c;
}

const ilsSymbolFormat: Intl.NumberFormatOptions = {
  style: 'currency',
  currency: 'ILS',
  currencyDisplay: 'symbol',
};

export function formatIls(value: number, options?: Intl.NumberFormatOptions): string {
  return new Intl.NumberFormat('en-US', { ...ilsSymbolFormat, ...options }).format(value);
}

export function formatIlsParts(value: number, options?: Intl.NumberFormatOptions): Intl.NumberFormatPart[] {
  return new Intl.NumberFormat('en-US', { ...ilsSymbolFormat, ...options }).formatToParts(value);
}

export function formatUsd(value: number, options?: Intl.NumberFormatOptions): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    currencyDisplay: 'symbol',
    ...options,
  }).format(value);
}

export function formatUsdParts(value: number, options?: Intl.NumberFormatOptions): Intl.NumberFormatPart[] {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    currencyDisplay: 'symbol',
    ...options,
  }).formatToParts(value);
}

/** Stored transaction price shown in major units: ILA → shekels (÷100), USD unchanged. */
export function formatStoredPriceForDisplay(value: number, currencyCode: string): string {
  const u = (currencyCode || '').trim().toUpperCase();
  if (u === 'ILA') return formatIls(value / 100);
  return formatInTransactionCurrency(value, currencyCode);
}

export function formatStoredPriceParts(value: number, currencyCode: string): Intl.NumberFormatPart[] {
  const u = (currencyCode || '').trim().toUpperCase();
  if (u === 'ILA') return formatIlsParts(value / 100);
  return formatInTransactionCurrencyParts(value, currencyCode);
}

/** Price/amount in the transaction's fiat (USD or shekels for ILS code). */
export function formatInTransactionCurrency(value: number, currencyCode: string): string {
  const c = normalizeCurrencyCode(currencyCode);
  if (c === 'ILS') return formatIls(value);
  if (c === 'USD') return formatUsd(value);
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: c,
    currencyDisplay: 'symbol',
  }).format(value);
}

export function formatInTransactionCurrencyParts(
  value: number,
  currencyCode: string,
): Intl.NumberFormatPart[] {
  const c = normalizeCurrencyCode(currencyCode);
  if (c === 'ILS') return formatIlsParts(value);
  if (c === 'USD') return formatUsdParts(value);
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: c,
    currencyDisplay: 'symbol',
  }).formatToParts(value);
}
