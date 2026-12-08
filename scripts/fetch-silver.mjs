// Fetch the Shanghai Gold Exchange Ag(T+D) quote and write it as static JSON for GitHub Pages.
// Usage: node scripts/fetch-silver.mjs <out.json> [previous-json-url]
// Order: delayed quote -> latest daily close (last 21 days) -> previous published value marked stale.
import {writeFileSync} from 'node:fs';

const [out, previousUrl] = process.argv.slice(2);
const delayedUrl = 'https://www.sge.com.cn/sjzx/yshqbg?type=history';
const dailyUrl = 'https://www.sge.com.cn/sjzx/quotation_daily_new';
const headers = {'User-Agent': 'Mozilla/5.0 (compatible; qing-feng-silver/1.0)'};

function pricePerGram(text) {
  const value = text?.replace(/<[^>]*>/g, '').replaceAll(',', '').trim();
  if (!/^\d+(\.\d+)?$/.test(value ?? '') || !(Number(value) > 0)) throw new Error('quote unavailable');
  return (Number(value) / 1000).toFixed(4);
}

export function parseDelayed(html) {
  const date = html.match(/上海黄金交易所\s*(\d{4})年\s*(\d{1,2})月\s*(\d{1,2})日延时行情/);
  const row = html.match(/<td\b[^>]*>\s*Ag\(T\+D\)\s*<\/td>\s*<td\b[^>]*>([\s\S]*?)<\/td>/i);
  if (!date) throw new Error('delayed quote unavailable');
  return {price: pricePerGram(row?.[1]), date: date.slice(1).map(p => p.padStart(2, '0')).join('-'), kind: 'delayed'};
}

export function parseDaily(html) {
  let newest;
  for (const row of html.replace(/<!--[\s\S]*?-->/g, '').matchAll(/<tr\b[^>]*>([\s\S]*?)<\/tr>/gi)) {
    const cells = Array.from(row[1].matchAll(/<td\b[^>]*>([\s\S]*?)<\/td>/gi), m => m[1].trim());
    const [date, contract] = cells;
    if (contract !== 'Ag(T+D)' || !/^\d{4}-\d{2}-\d{2}$/.test(date) || (newest && date <= newest.date)) continue;
    try { newest = {price: pricePerGram(cells[5]), date, kind: 'close'}; } catch { /* row without a valid close */ }
  }
  if (!newest) throw new Error('daily close unavailable');
  return newest;
}

async function page(url) {
  const response = await fetch(url, {headers, signal: AbortSignal.timeout(20000)});
  if (!response.ok) throw new Error(url + ' HTTP ' + response.status);
  return response.text();
}

const shanghaiDate = d => new Intl.DateTimeFormat('sv-SE', {timeZone: 'Asia/Shanghai'}).format(d);
let quote;
try {
  quote = parseDelayed(await page(delayedUrl));
} catch (error) {
  console.warn('delayed:', error.message);
  try {
    const end = new Date();
    const query = new URLSearchParams({start_date: shanghaiDate(new Date(end - 21 * 86400000)), end_date: shanghaiDate(end)});
    quote = parseDaily(await page(dailyUrl + '?' + query));
  } catch (error2) {
    console.warn('daily:', error2.message);
    if (previousUrl) {
      try {
        const previous = await (await fetch(previousUrl, {signal: AbortSignal.timeout(20000)})).json();
        if (previous?.price) quote = {...previous, stale: true};
      } catch (error3) { console.warn('previous:', error3.message); }
    }
  }
}
if (!quote) {
  console.error('No silver quote available');
  process.exit(1);
}
quote.checked = new Date().toISOString();
writeFileSync(out, JSON.stringify(quote) + '\n');
console.log(JSON.stringify(quote));
