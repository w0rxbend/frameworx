// SPDX-License-Identifier: GPL-3.0-or-later
// Counts as words, so the copy can say "twenty-eight frames in five lines" without anyone keeping it in
// step by hand. Used by scripts/sync-content.mjs (site-data.json) and astro.config.mjs (the docs' meta).

const ONES = [
  'zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten',
  'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen',
];
const TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];

/** 0..99 as English words ("twenty-eight"); anything else as digits. */
export function numberWord(n) {
  if (!Number.isInteger(n) || n < 0 || n > 99) return String(n);
  if (n < 20) return ONES[n];
  const t = TENS[Math.floor(n / 10)];
  return n % 10 ? `${t}-${ONES[n % 10]}` : t;
}

/** The same, capitalised for the start of a sentence ("Twenty-eight"). */
export function NumberWord(n) {
  const w = numberWord(n);
  return w.charAt(0).toUpperCase() + w.slice(1);
}
