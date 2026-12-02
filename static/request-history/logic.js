// The client's pure core (CLAUDE.md rule 6): no DOM, fetch, storage, timers or `new Date()`.
// Times are epoch milliseconds handed in by app.js.

const Logic = (() => {
  // A click on a time switches the whole column: local → relative → local.
  const TIME_MODES = ["local", "relative"];

  const nextMode = mode => TIME_MODES[(TIME_MODES.indexOf(mode) + 1) % TIME_MODES.length];

  function relative(thenMs, nowMs) {
    const s = Math.max(0, Math.round((nowMs - thenMs) / 1000));
    const [n, unit] =
      s < 60 ? [s, "s"] :
      s < 3600 ? [Math.floor(s / 60), "m"] :
      s < 86400 ? [Math.floor(s / 3600), "h"] :
      s < 86400 * 30 ? [Math.floor(s / 86400), "d"] :
      s < 86400 * 365 ? [Math.floor(s / 86400 / 30), "mo"] :
      [Math.floor(s / 86400 / 365), "y"];
    return s < 10 ? "just now" : `${n}${unit} ago`;
  }

  // "2026-11-30 22:35:03" in `timeZone` (an IANA name such as "Asia/Kolkata").
  function localTime(ms, timeZone) {
    const parts = Object.fromEntries(new Intl.DateTimeFormat("en-GB", {
      timeZone, hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", second: "2-digit",
    }).formatToParts(ms).map(p => [p.type, p.value]));
    return `${parts.year}-${parts.month}-${parts.day} ${parts.hour}:${parts.minute}:${parts.second}`;
  }

  const timeLabel = (mode, thenMs, nowMs, timeZone) =>
    mode === "relative" ? relative(thenMs, nowMs) : localTime(thenMs, timeZone);

  return { TIME_MODES, nextMode, relative, localTime, timeLabel };
})();

if (typeof module !== "undefined") module.exports = Logic;
