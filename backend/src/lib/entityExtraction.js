// Pulls checkable entities out of raw text (SMS body, call transcript, OCR output).
// Deliberately simple regexes — good enough for a hackathon demo, not a production NER model.

const PHONE_RE = /(01[0-9]|02|0[3-6][0-9]?|1[0-9]{3})[-.\s]?\d{3,4}[-.\s]?\d{4}/g;
const ACCOUNT_RE = /\b\d{2,6}-?\d{2,6}-?\d{2,8}\b/g;
const URL_RE = /https?:\/\/[^\s]+|(?:[a-z0-9-]+\.)+[a-z]{2,}(?:\/[^\s]*)?/gi;

export function extractEntities(text) {
  const phones = [...new Set((text.match(PHONE_RE) ?? []).map(normalizeNumber))];
  const urls = [...new Set(text.match(URL_RE) ?? [])];

  // Account numbers overlap heavily with phone-number-shaped strings, so exclude anything
  // already captured as a phone number.
  const accounts = [...new Set((text.match(ACCOUNT_RE) ?? []).map(normalizeNumber))].filter(
    (candidate) => !phones.includes(candidate),
  );

  return { phones, accounts, urls };
}

export function normalizeNumber(raw) {
  return raw.replace(/[-.\s]/g, "");
}
