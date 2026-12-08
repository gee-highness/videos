// Vertical platforms and how each handles links and calls to action (docs/PLATFORMS.md). Verify limits at upload time.
const cfg = require('../core/config.cjs');
const P = {
  shorts:   { name: 'YouTube Shorts', ext: 'shorts', links: 'related video + pinned comment', tags: 3, limit: 90, cta: (c) => `Full breakdown on the channel: tap the related video. ${c.channel.name} on YouTube.` },
  reels:    { name: 'Instagram Reels', ext: 'reels', links: 'link in bio (captions are not clickable)', tags: 5, limit: 90, cta: (c) => `Full video on YouTube: ${c.channel.name} (link in bio).` },
  tiktok:   { name: 'TikTok', ext: 'tiktok', links: 'link in bio; pin a comment', tags: 5, limit: 90, cta: (c) => `Full video on YouTube: ${c.channel.name} (link in bio).` },
  facebook: { name: 'Facebook Reels', ext: 'fb', links: 'URL in the caption is clickable', tags: 3, limit: 90, cta: (c, u) => `Full video: ${u.long || '[YouTube link]'}` },
  snapchat: { name: 'Snapchat Spotlight', ext: 'snap', links: 'no links in captions', tags: 3, limit: 60, cta: (c) => `Search ${c.channel.name} on YouTube for the full video.` },
  x:        { name: 'X (Twitter)', ext: 'x', links: 'link in a reply (thread)', tags: 2, limit: 90, cta: (c, u) => `Full video + every source: ${u.long || '[YouTube link]'} | ${u.wall || '[source wall link]'}` },
  threads:  { name: 'Threads', ext: 'threads', links: 'link in a reply', tags: 2, limit: 90, cta: (c, u) => `Full video: ${u.long || '[YouTube link]'}` },
  pinterest:{ name: 'Pinterest video pin', ext: 'pin', links: 'destination link on the pin', tags: 3, limit: 60, cta: (c) => `Watch the full video on ${c.channel.name}.` },
  linkedin: { name: 'LinkedIn video', ext: 'li', links: 'URL in the post body', tags: 3, limit: 90, cta: (c, u) => `Full analysis (sources included): ${u.long || '[YouTube link]'}` },
};
// The one safe frame that guards all of them: keep text and faces inside it.
const SAFE = { width: 1080, height: 1920, left: 60, right: 140, top: 150, bottom: 250 };
const ids = () => Object.keys(P);
module.exports = { PLATFORMS: P, SAFE, ids, cfg };
