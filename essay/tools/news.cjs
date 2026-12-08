/* What is happening right now: Google Trends and Google News feeds with the age of every headline (docs/STORIES.md).
   node essay/tools/news.cjs [hours]            top, trending and "viral" headlines for ZA, NG, US and GB (default 10 h)
   node essay/tools/news.cjs 48 "prison swap"   how widely one story is being carried (count and outlets)
   Headlines are leads, not facts: confirm every story with the research-desk skill before scripting. */
const hours = +process.argv[2] || 10, query = process.argv.slice(3).join(' ');
const un = (s) => s.replace(/<!\[CDATA\[|\]\]>/g, '').replace(/&amp;/g, '&').replace(/&#39;|&apos;/g, "'").replace(/&quot;/g, '"');
const tag = (x, t) => { const a = x.indexOf('<' + t); if (a < 0) return ''; const b = x.indexOf('>', a) + 1; return un(x.slice(b, x.indexOf('</' + t + '>', b))); };
const search = (q, g) => `https://news.google.com/rss/search?q=${encodeURIComponent(`${q} when:${Math.ceil(hours)}h`)}&hl=en-${g}&gl=${g}&ceid=${g}:en`;
const feeds = query ? [['search', search(query, 'US')]] : [
  ...['ZA', 'NG', 'US', 'GB'].map((g) => [`trending ${g}`, `https://trends.google.com/trending/rss?geo=${g}`]),
  ...['ZA', 'NG', 'US'].map((g) => [`top ${g}`, `https://news.google.com/rss?hl=en-${g}&gl=${g}&ceid=${g}:en`]),
  ['viral', search('viral', 'US')], ['viral ZA', search('viral', 'ZA')]];
(async () => {
  for (const [name, url] of feeds) {
    let xml;
    try { const r = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(30000) }); if (!r.ok) throw new Error(r.status); xml = await r.text(); }
    catch (e) { console.log(`\n== ${name}: failed (${e.message})`); continue; }
    const items = xml.split('<item>').slice(1).map((x) => ({ title: tag(x, 'title'), age: (Date.now() - Date.parse(tag(x, 'pubDate'))) / 36e5, traffic: tag(x, 'ht:approx_traffic'), news: tag(x, 'ht:news_item_title') }))
      .filter((i) => i.age <= hours);
    console.log(`\n== ${name} (${items.length}${query ? ' headlines' : ''})`);
    for (const i of items.slice(0, query ? 40 : 15)) console.log(`${i.age.toFixed(1).padStart(5)}h ${i.traffic ? `[${i.traffic}] ` : ''}${i.title}${i.news ? ' :: ' + i.news : ''}`);
  }
})();
