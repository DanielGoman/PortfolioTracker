import { Fragment } from 'react';

/** Renders Intl currency parts with a slightly larger currency glyph (₪, $, …). */
export function CurrencyPartsText({ parts }: { parts: Intl.NumberFormatPart[] }) {
  return (
    <>
      {parts.map((p, i) =>
        p.type === 'currency' ? (
          <span key={i} className="currency-glyph-lg">
            {p.value}
          </span>
        ) : (
          <Fragment key={i}>{p.value}</Fragment>
        ),
      )}
    </>
  );
}
