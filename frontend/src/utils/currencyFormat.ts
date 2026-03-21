/**
 * Portfolio fiat: USD + ILA (agorot in storage). Display shekels via formatIls (ILS = ILA/100).
 * Use `currencyDisplay: 'code'` with en-US for consistent formatting.
 */

export function normalizeCurrencyCode(code: string): string {
  const u = (code || '').trim().toUpperCase();
  if (u === 'NIS' || u === 'ILR') return 'ILS';
  return u;
}

const ilsCodeFormat: Intl.NumberFormatOptions = {
  style: 'currency',
  currency: 'ILS',
  currencyDisplay: 'code',
};

export function formatIls(value: number, options?: Intl.NumberFormatOptions): string {
  return new Intl.NumberFormat('en-US', { ...ilsCodeFormat, ...options }).format(value);
}

export function formatUsd(value: number, options?: Intl.NumberFormatOptions): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    currencyDisplay: 'code',
    ...options,
  }).format(value);
}

/** Stored transaction price shown in major units: ILA → shekels (÷100), USD unchanged. */
export function formatStoredPriceForDisplay(value: number, currencyCode: string): string {
  const u = (currencyCode || '').trim().toUpperCase();
  if (u === 'ILA') return formatIls(value / 100);
  return formatInTransactionCurrency(value, currencyCode);
}

/** Price/amount in the transaction's fiat (USD or shekels for ILS code). */
export function formatInTransactionCurrency(value: number, currencyCode: string): string {
  const c = normalizeCurrencyCode(currencyCode);
  if (c === 'ILS') return formatIls(value);
  if (c === 'USD') return formatUsd(value);
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: c,
    currencyDisplay: 'code',
  }).format(value);
}
