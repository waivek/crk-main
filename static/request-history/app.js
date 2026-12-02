// The client's shell (CLAUDE.md rule 6): reads the clock, the browser's time zone and the DOM,
// asks logic.js what to show, and writes it back.

$(function () {
  const timeZone = Intl.DateTimeFormat().resolvedOptions().timeZone;
  let mode = "local";
  try { mode = Logic.TIME_MODES.includes(localStorage.timeMode) ? localStorage.timeMode : mode; } catch {}

  function renderTimes() {
    const now = Date.now();
    $(".rel").each(function () {
      this.textContent = Logic.timeLabel(mode, Date.parse(this.dataset.at), now, timeZone);
    });
  }

  $(document).on("click", ".rel", function () {
    mode = Logic.nextMode(mode);
    try { localStorage.timeMode = mode; } catch {}
    renderTimes();
  });

  $("#tz").text(timeZone);
  renderTimes();
});
