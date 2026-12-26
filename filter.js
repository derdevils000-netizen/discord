const defaultWords = ['금지어'];
const normalize = (text) => text.normalize('NFKC').toLowerCase().replace(/[\p{P}\p{Z}\p{Cf}\p{M}\s_]/gu, '');

class Filter {
  constructor(words = defaultWords, windowMs = 5000, limit = 6, repeatLimit = 3) {
    this.words = words.map(normalize).filter(Boolean);
    this.windowMs = windowMs;
    this.limit = limit;
    this.repeatLimit = repeatLimit;
    this.history = new Map();
  }
  check(guildId, userId, content, settings, now = Date.now(), countMessage = true) {
    const normalized = normalize(content);
    if (settings.spam && countMessage) {
      const key = `${guildId}:${userId}`;
      const recent = (this.history.get(key) || []).filter((entry) => now - entry.at < this.windowMs);
      recent.push({ at: now, text: normalized });
      this.history.set(key, recent.slice(-this.limit));
      if (recent.length >= this.limit || (normalized && recent.filter((entry) => entry.text === normalized).length >= this.repeatLimit)) {
        return '도배 감지';
      }
    }
    if (settings.profanity && this.words.some((word) => normalized.includes(word))) return '비속어 감지';
    return null;
  }
  cleanup(now = Date.now()) {
    for (const [key, entries] of this.history) {
      if (!entries.length || now - entries.at(-1).at >= this.windowMs) this.history.delete(key);
    }
  }
}
module.exports = { Filter, normalize };
