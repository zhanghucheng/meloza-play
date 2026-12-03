/* Meloza Play — Tactile Zero-Dependency Game Runtime (ClueGrid, CrownGrid, PicGrid) */
window.MelozaPlay = (function () {
  const REGION_COLORS = [
    "#f8d7da", "#d1e7dd", "#cfe2ff", "#fff3cd", "#e2d9f3",
    "#fce5cd", "#d1ecf1", "#f5c6cb", "#d6eadf"
  ];

  function fmtTime(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  }

  function recordSolve(gameKey, puzzleId, seconds) {
    try {
      const store = JSON.parse(localStorage.getItem("meloza_play_stats_v1") || "{}");
      if (!store.solved) store.solved = {};
      store.solved[puzzleId] = { seconds, at: new Date().toISOString() };
      const today = new Date().toISOString().slice(0, 10);
      if (store.lastDay !== today) {
        const y = new Date(Date.now() - 86400000).toISOString().slice(0, 10);
        store.streak = store.lastDay === y ? (store.streak || 0) + 1 : 1;
        store.lastDay = today;
      }
      localStorage.setItem("meloza_play_stats_v1", JSON.stringify(store));
      window.dispatchEvent(new CustomEvent("meloza:stats", { detail: store }));
      return store;
    } catch (_) {
      return { streak: 1, solved: {} };
    }
  }

  function getStats() {
    try {
      return JSON.parse(localStorage.getItem("meloza_play_stats_v1") || '{"streak":0,"solved":{}}');
    } catch (_) {
      return { streak: 0, solved: {} };
    }
  }

  function copyShare(text, btn) {
    const done = () => {
      const orig = btn.textContent;
      btn.textContent = "✓ Copied Share Card!";
      setTimeout(() => (btn.textContent = orig), 2200);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
    } else {
      fallbackCopy(text, done);
    }
  }

  function fallbackCopy(text, cb) {
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); } catch (_) {}
    ta.remove();
    cb();
  }

  /* ======================== 1. CLUEGRID ======================== */
  function mountClueGrid(container, puzzle, opts = {}) {
    const n = puzzle.size;
    // 3 subgrids: SI (suspect x item), SL (suspect x loc), LI (loc x item)
    const state = {
      SI: Array.from({ length: n }, () => Array(n).fill(0)),
      SL: Array.from({ length: n }, () => Array(n).fill(0)),
      LI: Array.from({ length: n }, () => Array(n).fill(0)),
      checkedClues: {},
      autoX: true,
      hintsUsed: 0,
      solved: false,
      seconds: 0,
      history: []
    };

    let timerId = null;
    function startTimer() {
      if (timerId || state.solved) return;
      timerId = setInterval(() => {
        if (!state.solved) {
          state.seconds++;
          const el = container.querySelector(".mp-timer");
          if (el) el.textContent = fmtTime(state.seconds);
        }
      }, 1000);
    }

    function pushHistory() {
      state.history.push(JSON.stringify({ SI: state.SI, SL: state.SL, LI: state.LI }));
      if (state.history.length > 60) state.history.shift();
    }

    function setCell(gridKey, r, c, forceVal) {
      startTimer();
      pushHistory();
      const g = state[gridKey];
      const next = forceVal !== undefined ? forceVal : (g[r][c] === 0 ? -1 : g[r][c] === -1 ? 1 : 0);
      g[r][c] = next;
      if (next === 1 && state.autoX) {
        for (let k = 0; k < n; k++) {
          if (k !== c && g[r][k] === 0) g[r][k] = -1;
          if (k !== r && g[k][c] === 0) g[k][c] = -1;
        }
      }
      renderGrid();
    }

    function renderGrid() {
      container.querySelectorAll(".cg-cell").forEach((btn) => {
        const g = btn.dataset.g;
        const r = Number(btn.dataset.r);
        const c = Number(btn.dataset.c);
        const v = state[g][r][c];
        btn.classList.remove("is-yes", "is-no");
        if (v === 1) {
          btn.classList.add("is-yes");
          btn.textContent = "✓";
        } else if (v === -1) {
          btn.classList.add("is-no");
          btn.textContent = "×";
        } else {
          btn.textContent = "";
        }
      });
    }

    const suspectsHtml = puzzle.suspects.map((s) =>
      `<div class="cg-card-mini"><span class="cg-emoji">${s.emoji}</span><div><strong>${s.name}</strong><div class="mp-muted">${s.bio}</div></div></div>`
    ).join("");

    const cluesHtml = puzzle.clues.map((cl, idx) =>
      `<li class="cg-clue-item" data-idx="${idx}"><span class="cg-clue-num">${idx + 1}.</span> <span>${cl}</span></li>`
    ).join("");

    // Build L-shaped logic matrix HTML
    let gridHtml = `<table class="cg-table"><thead><tr><th class="cg-corner">Logic Grid</th>`;
    puzzle.items.forEach((it) => {
      gridHtml += `<th class="cg-col-hdr"><div class="cg-hdr-inner"><span>${it.emoji}</span><span>${it.name}</span></div></th>`;
    });
    puzzle.locations.forEach((loc, idx) => {
      gridHtml += `<th class="cg-col-hdr ${idx === 0 ? "cg-sep-left" : ""}"><div class="cg-hdr-inner"><span>${loc.emoji}</span><span>${loc.name}</span></div></th>`;
    });
    gridHtml += `</tr></thead><tbody>`;

    // Top band: Suspects vs Items & Locations
    puzzle.suspects.forEach((s, r) => {
      gridHtml += `<tr><th class="cg-row-hdr">${s.emoji} ${s.name}</th>`;
      puzzle.items.forEach((_, c) => {
        gridHtml += `<td><button type="button" class="cg-cell" data-g="SI" data-r="${r}" data-c="${c}" aria-label="${s.name} - ${puzzle.items[c].name}"></button></td>`;
      });
      puzzle.locations.forEach((_, c) => {
        gridHtml += `<td class="${c === 0 ? "cg-sep-left" : ""}"><button type="button" class="cg-cell" data-g="SL" data-r="${r}" data-c="${c}" aria-label="${s.name} - ${puzzle.locations[c].name}"></button></td>`;
      });
      gridHtml += `</tr>`;
    });

    // Bottom band: Locations vs Items
    puzzle.locations.forEach((loc, r) => {
      gridHtml += `<tr class="${r === 0 ? "cg-sep-top" : ""}"><th class="cg-row-hdr">${loc.emoji} ${loc.name}</th>`;
      puzzle.items.forEach((_, c) => {
        gridHtml += `<td><button type="button" class="cg-cell" data-g="LI" data-r="${r}" data-c="${c}" aria-label="${loc.name} - ${puzzle.items[c].name}"></button></td>`;
      });
      gridHtml += `<td colspan="${n}" class="cg-dead-zone"><span>Click: × → ✓ → Clear<br/>Right-click: ✓</span></td>`;
      gridHtml += `</tr>`;
    });
    gridHtml += `</tbody></table>`;

    container.innerHTML = `
      <div class="mp-game-shell">
        <div class="mp-topbar">
          <div>
            <span class="mp-pill">${puzzle.genre}</span>
            <span class="mp-pill mp-pill-diff">${puzzle.difficulty.toUpperCase()} · ${n}×${n}</span>
            <h2 class="mp-game-title">Case #${String(puzzle.caseNumber).padStart(2, "0")}: ${puzzle.title}</h2>
          </div>
          <div class="mp-controls">
            <span class="mp-timer">00:00</span>
            <button type="button" class="mp-btn-ghost mp-undo">Undo</button>
            <button type="button" class="mp-btn-ghost mp-hint">Hint</button>
            <button type="button" class="mp-btn-ghost mp-reset">Reset</button>
          </div>
        </div>
        <p class="mp-story">${puzzle.hook}</p>

        <div class="cg-layout">
          <div class="cg-left">
            <div class="mp-box">
              <div class="mp-box-head">
                <h3>Detective Clues</h3>
                <span class="mp-muted">Tap a clue to cross it off</span>
              </div>
              <ul class="cg-clues">${cluesHtml}</ul>
              <div class="cg-final-evidence">🔎 ${puzzle.crimeClue}</div>
            </div>
            <div class="mp-box" style="margin-top:14px;">
              <h3>Suspects Dossier</h3>
              <div class="cg-dossier">${suspectsHtml}</div>
            </div>
          </div>

          <div class="cg-right">
            <div class="mp-box">
              <div class="mp-box-head">
                <h3>Deduction Matrix</h3>
                <label class="mp-toggle"><input type="checkbox" class="cg-autox" checked /> Auto-× on ✓</label>
              </div>
              <div class="cg-table-wrap">${gridHtml}</div>
            </div>

            <div class="mp-box cg-accuse-box" style="margin-top:14px;">
              <h3>Make Your Final Accusation</h3>
              <div class="cg-accuse-row">
                <select class="cg-sel-s">
                  <option value="">Who did it?</option>
                  ${puzzle.suspects.map((s, i) => `<option value="${i}">${s.emoji} ${s.name}</option>`).join("")}
                </select>
                <select class="cg-sel-i">
                  <option value="">With what item?</option>
                  ${puzzle.items.map((it, i) => `<option value="${i}">${it.emoji} ${it.name}</option>`).join("")}
                </select>
                <select class="cg-sel-l">
                  <option value="">In which location?</option>
                  ${puzzle.locations.map((loc, i) => `<option value="${i}">${loc.emoji} ${loc.name}</option>`).join("")}
                </select>
                <button type="button" class="mp-btn-primary cg-submit">Accuse</button>
              </div>
              <div class="mp-feedback" aria-live="polite"></div>
            </div>
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll(".cg-cell").forEach((btn) => {
      btn.addEventListener("click", () => setCell(btn.dataset.g, Number(btn.dataset.r), Number(btn.dataset.c)));
      btn.addEventListener("contextmenu", (e) => {
        e.preventDefault();
        const g = btn.dataset.g, r = Number(btn.dataset.r), c = Number(btn.dataset.c);
        setCell(g, r, c, state[g][r][c] === 1 ? 0 : 1);
      });
    });

    container.querySelectorAll(".cg-clue-item").forEach((li) => {
      li.addEventListener("click", () => li.classList.toggle("is-done"));
    });

    container.querySelector(".cg-autox").addEventListener("change", (e) => {
      state.autoX = e.target.checked;
    });

    container.querySelector(".mp-undo").addEventListener("click", () => {
      if (!state.history.length) return;
      const prev = JSON.parse(state.history.pop());
      state.SI = prev.SI; state.SL = prev.SL; state.LI = prev.LI;
      renderGrid();
    });

    container.querySelector(".mp-reset").addEventListener("click", () => {
      pushHistory();
      state.SI = Array.from({ length: n }, () => Array(n).fill(0));
      state.SL = Array.from({ length: n }, () => Array(n).fill(0));
      state.LI = Array.from({ length: n }, () => Array(n).fill(0));
      renderGrid();
    });

    container.querySelector(".mp-hint").addEventListener("click", () => {
      startTimer();
      state.hintsUsed++;
      // Reveal one true suspect->item or suspect->loc link not yet marked ✓
      for (let s = 0; s < n; s++) {
        const ti = puzzle.solution.suspectToItem[s];
        if (state.SI[s][ti] !== 1) {
          setCell("SI", s, ti, 1);
          return;
        }
        const tl = puzzle.solution.suspectToLoc[s];
        if (state.SL[s][tl] !== 1) {
          setCell("SL", s, tl, 1);
          return;
        }
      }
    });

    container.querySelector(".cg-submit").addEventListener("click", () => {
      startTimer();
      const sVal = container.querySelector(".cg-sel-s").value;
      const iVal = container.querySelector(".cg-sel-i").value;
      const lVal = container.querySelector(".cg-sel-l").value;
      const fb = container.querySelector(".mp-feedback");
      if (sVal === "" || iVal === "" || lVal === "") {
        fb.className = "mp-feedback is-warn";
        fb.textContent = "Please choose a suspect, an item, and a location first.";
        return;
      }
      const sol = puzzle.solution;
      if (Number(sVal) === sol.culprit && Number(iVal) === sol.weapon && Number(lVal) === sol.location) {
        state.solved = true;
        clearInterval(timerId);
        const stats = recordSolve("cluegrid", puzzle.id, state.seconds);
        const shareText = `🕵️ ClueGrid Case #${String(puzzle.caseNumber).padStart(2, "0")} — "${puzzle.title}"\n⏱️ ${fmtTime(state.seconds)} | 💡 ${state.hintsUsed} hints | 🔥 Streak: ${stats.streak}\nPlay free: https://play.meloza.app`;
        fb.className = "mp-feedback is-win";
        fb.innerHTML = `
          <div><strong>🎉 Case Solved!</strong> ${puzzle.suspects[sol.culprit].name} used the ${puzzle.items[sol.weapon].name} in the ${puzzle.locations[sol.location].name} (${fmtTime(state.seconds)}).</div>
          <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
            <button type="button" class="mp-btn-primary mp-share-btn">📋 Copy Emoji Share Card</button>
            ${opts.nextUrl ? `<a class="mp-btn-ghost" href="${opts.nextUrl}">Next Mystery →</a>` : ""}
          </div>
        `;
        fb.querySelector(".mp-share-btn").addEventListener("click", (e) => copyShare(shareText, e.target));
      } else {
        fb.className = "mp-feedback is-err";
        fb.textContent = "Not quite! Double-check the clues and your deduction grid — one link doesn't match.";
      }
    });
  }

  /* ======================== 2. CROWNGRID ======================== */
  function mountCrownGrid(container, puzzle, opts = {}) {
    const n = puzzle.size;
    // 0 empty, -1 X, 1 crown
    let board = Array.from({ length: n }, () => Array(n).fill(0));
    let history = [];
    let seconds = 0;
    let solved = false;
    let hintsUsed = 0;
    let autoX = true;
    let timerId = null;

    function startTimer() {
      if (timerId || solved) return;
      timerId = setInterval(() => {
        if (!solved) {
          seconds++;
          const el = container.querySelector(".mp-timer");
          if (el) el.textContent = fmtTime(seconds);
        }
      }, 1000);
    }

    function getConflicts() {
      const bad = new Set();
      const crowns = [];
      for (let r = 0; r < n; r++)
        for (let c = 0; c < n; c++)
          if (board[r][c] === 1) crowns.push([r, c]);

      for (let i = 0; i < crowns.length; i++) {
        for (let j = i + 1; j < crowns.length; j++) {
          const [r1, c1] = crowns[i];
          const [r2, c2] = crowns[j];
          const sameRow = r1 === r2;
          const sameCol = c1 === c2;
          const sameReg = puzzle.regions[r1][c1] === puzzle.regions[r2][c2];
          const touches = Math.abs(r1 - r2) <= 1 && Math.abs(c1 - c2) <= 1;
          if (sameRow || sameCol || sameReg || touches) {
            bad.add(`${r1},${c1}`);
            bad.add(`${r2},${c2}`);
          }
        }
      }
      return { bad, crowns };
    }

    function render() {
      const { bad, crowns } = getConflicts();
      container.querySelectorAll(".cr-cell").forEach((el) => {
        const r = Number(el.dataset.r), c = Number(el.dataset.c);
        const v = board[r][c];
        el.classList.toggle("is-bad", bad.has(`${r},${c}`));
        el.classList.toggle("is-crown", v === 1);
        el.classList.toggle("is-x", v === -1);
        el.textContent = v === 1 ? "👑" : v === -1 ? "×" : "";
      });
      const cntEl = container.querySelector(".cr-count");
      if (cntEl) cntEl.textContent = `${crowns.length} / ${n} 👑`;

      if (!solved && crowns.length === n && bad.size === 0) {
        solved = true;
        clearInterval(timerId);
        const stats = recordSolve("crowngrid", puzzle.id, seconds);
        const shareText = `👑 CrownGrid #${puzzle.puzzleNumber} (${n}×${n} ${puzzle.difficulty})\n⏱️ ${fmtTime(seconds)} | 💡 ${hintsUsed} hints | 🔥 Streak: ${stats.streak}\n${"👑".repeat(Math.min(n, 6))}\nPlay free: https://play.meloza.app`;
        const fb = container.querySelector(".mp-feedback");
        fb.className = "mp-feedback is-win";
        fb.innerHTML = `
          <div><strong>🎉 Royal Victory!</strong> Solved ${n}×${n} CrownGrid in ${fmtTime(seconds)}.</div>
          <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
            <button type="button" class="mp-btn-primary mp-share-btn">📋 Copy Emoji Share Card</button>
            ${opts.nextUrl ? `<a class="mp-btn-ghost" href="${opts.nextUrl}">Next CrownGrid →</a>` : ""}
          </div>
        `;
        fb.querySelector(".mp-share-btn").addEventListener("click", (e) => copyShare(shareText, e.target));
      }
    }

    function toggleCell(r, c, forceVal) {
      if (solved) return;
      startTimer();
      history.push(JSON.stringify(board));
      if (history.length > 80) history.shift();
      const cur = board[r][c];
      const nxt = forceVal !== undefined ? forceVal : (cur === 0 ? -1 : cur === -1 ? 1 : 0);
      board[r][c] = nxt;
      if (nxt === 1 && autoX) {
        const reg = puzzle.regions[r][c];
        for (let rr = 0; rr < n; rr++) {
          for (let cc = 0; cc < n; cc++) {
            if (rr === r && cc === c) continue;
            const touches = Math.abs(rr - r) <= 1 && Math.abs(cc - c) <= 1;
            if ((rr === r || cc === c || puzzle.regions[rr][cc] === reg || touches) && board[rr][cc] === 0) {
              board[rr][cc] = -1;
            }
          }
        }
      }
      render();
    }

    let cellsHtml = "";
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        const reg = puzzle.regions[r][c];
        const bg = REGION_COLORS[reg % REGION_COLORS.length];
        const bt = r === 0 || puzzle.regions[r - 1][c] !== reg ? "2.5px solid #1f1a17" : "1px solid rgba(31,26,23,0.16)";
        const bb = r === n - 1 || puzzle.regions[r + 1][c] !== reg ? "2.5px solid #1f1a17" : "1px solid rgba(31,26,23,0.16)";
        const bl = c === 0 || puzzle.regions[r][c - 1] !== reg ? "2.5px solid #1f1a17" : "1px solid rgba(31,26,23,0.16)";
        const br = c === n - 1 || puzzle.regions[r][c + 1] !== reg ? "2.5px solid #1f1a17" : "1px solid rgba(31,26,23,0.16)";
        cellsHtml += `<button type="button" class="cr-cell" data-r="${r}" data-c="${c}" style="background:${bg};border-top:${bt};border-bottom:${bb};border-left:${bl};border-right:${br};"></button>`;
      }
    }

    container.innerHTML = `
      <div class="mp-game-shell">
        <div class="mp-topbar">
          <div>
            <span class="mp-pill">CrownGrid Logic</span>
            <span class="mp-pill mp-pill-diff">${puzzle.difficulty.toUpperCase()} · ${n}×${n}</span>
            <h2 class="mp-game-title">${puzzle.title}</h2>
          </div>
          <div class="mp-controls">
            <span class="cr-count mp-pill">0 / ${n} 👑</span>
            <span class="mp-timer">00:00</span>
            <button type="button" class="mp-btn-ghost mp-undo">Undo</button>
            <button type="button" class="mp-btn-ghost mp-hint">Hint</button>
            <button type="button" class="mp-btn-ghost mp-reset">Reset</button>
          </div>
        </div>
        <p class="mp-story">Place <strong>exactly 1 crown (👑)</strong> in every row, column, and colored region. Crowns cannot touch each other — not even diagonally. Tap once for <strong>×</strong>, twice for <strong>👑</strong>.</p>
        <div class="cr-stage">
          <div class="cr-board" style="grid-template-columns: repeat(${n}, minmax(36px, 54px));">${cellsHtml}</div>
          <div class="cr-side">
            <label class="mp-toggle"><input type="checkbox" class="cr-autox" checked /> Auto-× blocked squares</label>
            <div class="mp-feedback" aria-live="polite" style="margin-top:12px;"></div>
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll(".cr-cell").forEach((el) => {
      el.addEventListener("click", () => toggleCell(Number(el.dataset.r), Number(el.dataset.c)));
      el.addEventListener("contextmenu", (e) => {
        e.preventDefault();
        const r = Number(el.dataset.r), c = Number(el.dataset.c);
        toggleCell(r, c, board[r][c] === 1 ? 0 : 1);
      });
    });
    container.querySelector(".cr-autox").addEventListener("change", (e) => (autoX = e.target.checked));
    container.querySelector(".mp-undo").addEventListener("click", () => {
      if (!history.length) return;
      board = JSON.parse(history.pop());
      render();
    });
    container.querySelector(".mp-reset").addEventListener("click", () => {
      history.push(JSON.stringify(board));
      board = Array.from({ length: n }, () => Array(n).fill(0));
      render();
    });
    container.querySelector(".mp-hint").addEventListener("click", () => {
      if (solved) return;
      startTimer();
      hintsUsed++;
      for (let r = 0; r < n; r++) {
        const c = puzzle.solution[r];
        if (board[r][c] !== 1) {
          toggleCell(r, c, 1);
          return;
        }
      }
    });
  }

  /* ======================== 3. PICGRID (NONOGRAM) ======================== */
  function mountPicGrid(container, puzzle, opts = {}) {
    const h = puzzle.height, w = puzzle.width;
    let board = Array.from({ length: h }, () => Array(w).fill(0)); // 0 empty, 1 fill, -1 X
    let mode = 1; // 1 = Fill, -1 = Mark X
    let dragging = false;
    let dragVal = 1;
    let seconds = 0;
    let solved = false;
    let hintsUsed = 0;
    let timerId = null;

    function startTimer() {
      if (timerId || solved) return;
      timerId = setInterval(() => {
        if (!solved) {
          seconds++;
          const el = container.querySelector(".mp-timer");
          if (el) el.textContent = fmtTime(seconds);
        }
      }, 1000);
    }

    function lineRuns(arr) {
      const out = [];
      let run = 0;
      for (const v of arr) {
        if (v === 1) run++;
        else if (run > 0) { out.push(run); run = 0; }
      }
      if (run > 0) out.push(run);
      return out.length ? out : [0];
    }

    function arrEq(a, b) {
      return a.length === b.length && a.every((v, i) => v === b[i]);
    }

    function render() {
      let allMatch = true;
      for (let r = 0; r < h; r++) {
        const ok = arrEq(lineRuns(board[r]), puzzle.rowClues[r]);
        if (!ok) allMatch = false;
        const clueEl = container.querySelector(`.pg-rclue[data-r="${r}"]`);
        if (clueEl) clueEl.classList.toggle("is-ok", ok);
      }
      for (let c = 0; c < w; c++) {
        const col = board.map((row) => row[c]);
        const ok = arrEq(lineRuns(col), puzzle.colClues[c]);
        if (!ok) allMatch = false;
        const clueEl = container.querySelector(`.pg-cclue[data-c="${c}"]`);
        if (clueEl) clueEl.classList.toggle("is-ok", ok);
      }

      container.querySelectorAll(".pg-cell").forEach((el) => {
        const r = Number(el.dataset.r), c = Number(el.dataset.c);
        const v = board[r][c];
        el.classList.toggle("is-fill", v === 1);
        el.classList.toggle("is-x", v === -1);
        el.style.background = v === 1 ? (solved ? puzzle.accent : "#1f1a17") : "";
        el.textContent = v === -1 && !solved ? "×" : "";
      });

      if (!solved && allMatch) {
        solved = true;
        clearInterval(timerId);
        // Re-tint cells in full accent color
        container.querySelectorAll(".pg-cell").forEach((el) => {
          const r = Number(el.dataset.r), c = Number(el.dataset.c);
          if (board[r][c] === 1) el.style.background = puzzle.accent;
          if (board[r][c] === -1) el.textContent = "";
        });
        const stats = recordSolve("picgrid", puzzle.id, seconds);
        const shareText = `🎨 PicGrid #${String(puzzle.puzzleNumber).padStart(2, "0")} — "${puzzle.title}" (${w}×${h})\n⏱️ ${fmtTime(seconds)} | 💡 ${hintsUsed} hints | 🔥 Streak: ${stats.streak}\nPlay free: https://play.meloza.app`;
        const fb = container.querySelector(".mp-feedback");
        fb.className = "mp-feedback is-win";
        fb.innerHTML = `
          <div><strong>🎨 Artwork Revealed: "${puzzle.title}"!</strong> Completed in ${fmtTime(seconds)}.</div>
          <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
            <button type="button" class="mp-btn-primary mp-share-btn">📋 Copy Emoji Share Card</button>
            ${opts.nextUrl ? `<a class="mp-btn-ghost" href="${opts.nextUrl}">Next Pixel Art →</a>` : ""}
          </div>
        `;
        fb.querySelector(".mp-share-btn").addEventListener("click", (e) => copyShare(shareText, e.target));
      }
    }

    let tableHtml = `<table class="pg-table"><thead><tr><th class="pg-corner"></th>`;
    for (let c = 0; c < w; c++) {
      tableHtml += `<th class="pg-cclue ${c > 0 && c % 5 === 0 ? "pg-sep-l" : ""}" data-c="${c}">${puzzle.colClues[c].map((x) => `<div>${x}</div>`).join("")}</th>`;
    }
    tableHtml += `</tr></thead><tbody>`;
    for (let r = 0; r < h; r++) {
      tableHtml += `<tr class="${r > 0 && r % 5 === 0 ? "pg-sep-t" : ""}"><th class="pg-rclue" data-r="${r}">${puzzle.rowClues[r].map((x) => `<span>${x}</span>`).join("")}</th>`;
      for (let c = 0; c < w; c++) {
        tableHtml += `<td class="${c > 0 && c % 5 === 0 ? "pg-sep-l" : ""}"><button type="button" class="pg-cell" data-r="${r}" data-c="${c}"></button></td>`;
      }
      tableHtml += `</tr>`;
    }
    tableHtml += `</tbody></table>`;

    container.innerHTML = `
      <div class="mp-game-shell">
        <div class="mp-topbar">
          <div>
            <span class="mp-pill">PicGrid Nonogram · ${puzzle.category}</span>
            <span class="mp-pill mp-pill-diff">${puzzle.difficulty.toUpperCase()} · ${w}×${h}</span>
            <h2 class="mp-game-title">PicGrid #${String(puzzle.puzzleNumber).padStart(2, "0")}: ${opts.hideTitle ? "Mystery Pixel Art" : puzzle.title}</h2>
          </div>
          <div class="mp-controls">
            <span class="mp-timer">00:00</span>
            <button type="button" class="mp-btn-ghost pg-mode-fill is-active">■ Fill</button>
            <button type="button" class="mp-btn-ghost pg-mode-x">× Mark</button>
            <button type="button" class="mp-btn-ghost mp-hint">Hint</button>
            <button type="button" class="mp-btn-ghost mp-reset">Reset</button>
          </div>
        </div>
        <p class="mp-story">Numbers show consecutive filled blocks in each row and column. Click & drag to shade squares (right-click to mark <strong>×</strong>) and reveal the hidden cozy pixel illustration.</p>
        <div class="pg-stage">
          <div class="pg-wrap">${tableHtml}</div>
          <div class="mp-feedback" aria-live="polite" style="margin-top:14px;"></div>
        </div>
      </div>
    `;

    const applyCell = (r, c, val) => {
      if (solved) return;
      startTimer();
      board[r][c] = val;
      render();
    };

    container.querySelectorAll(".pg-cell").forEach((el) => {
      el.addEventListener("mousedown", (e) => {
        e.preventDefault();
        const r = Number(el.dataset.r), c = Number(el.dataset.c);
        const tool = e.button === 2 ? -1 : mode;
        dragVal = board[r][c] === tool ? 0 : tool;
        dragging = true;
        applyCell(r, c, dragVal);
      });
      el.addEventListener("mouseenter", () => {
        if (!dragging) return;
        applyCell(Number(el.dataset.r), Number(el.dataset.c), dragVal);
      });
      el.addEventListener("contextmenu", (e) => e.preventDefault());
    });
    window.addEventListener("mouseup", () => (dragging = false));

    const btnFill = container.querySelector(".pg-mode-fill");
    const btnX = container.querySelector(".pg-mode-x");
    btnFill.addEventListener("click", () => { mode = 1; btnFill.classList.add("is-active"); btnX.classList.remove("is-active"); });
    btnX.addEventListener("click", () => { mode = -1; btnX.classList.add("is-active"); btnFill.classList.remove("is-active"); });

    container.querySelector(".mp-reset").addEventListener("click", () => {
      board = Array.from({ length: h }, () => Array(w).fill(0));
      render();
    });
    container.querySelector(".mp-hint").addEventListener("click", () => {
      if (solved) return;
      startTimer();
      hintsUsed++;
      for (let r = 0; r < h; r++) {
        for (let c = 0; c < w; c++) {
          const want = puzzle.solution[r][c] === 1 ? 1 : -1;
          if (board[r][c] !== want && puzzle.solution[r][c] === 1) {
            board[r][c] = 1;
            render();
            return;
          }
        }
      }
    });
  }

  /* ======================== 4. SUNMOON (TANGO) ======================== */
  function mountSunMoon(container, puzzle, opts = {}) {
    const n = puzzle.size;
    const half = n / 2;
    const locked = new Map();
    puzzle.givens.forEach((g) => locked.set(`${g.r},${g.c}`, g.v));

    let board = Array.from({ length: n }, (_, r) =>
      Array.from({ length: n }, (_, c) => (locked.has(`${r},${c}`) ? locked.get(`${r},${c}`) : -1))
    );
    let history = [];
    let seconds = 0;
    let solved = false;
    let hintsUsed = 0;
    let timerId = null;

    function startTimer() {
      if (timerId || solved) return;
      timerId = setInterval(() => {
        if (!solved) {
          seconds++;
          const el = container.querySelector(".mp-timer");
          if (el) el.textContent = fmtTime(seconds);
        }
      }, 1000);
    }

    function evaluate() {
      const badCells = new Set();
      const badH = new Set();
      const badV = new Set();
      let filled = 0;

      for (let r = 0; r < n; r++) {
        let s = 0, m = 0;
        for (let c = 0; c < n; c++) {
          const v = board[r][c];
          if (v === 1) { s++; filled++; }
          else if (v === 0) { m++; filled++; }
        }
        if (s > half || m > half) {
          for (let c = 0; c < n; c++) if (board[r][c] === (s > half ? 1 : 0)) badCells.add(`${r},${c}`);
        }
        for (let c = 0; c < n - 2; c++) {
          if (board[r][c] !== -1 && board[r][c] === board[r][c + 1] && board[r][c] === board[r][c + 2]) {
            badCells.add(`${r},${c}`); badCells.add(`${r},${c + 1}`); badCells.add(`${r},${c + 2}`);
          }
        }
      }

      for (let c = 0; c < n; c++) {
        let s = 0, m = 0;
        for (let r = 0; r < n; r++) {
          if (board[r][c] === 1) s++;
          else if (board[r][c] === 0) m++;
        }
        if (s > half || m > half) {
          for (let r = 0; r < n; r++) if (board[r][c] === (s > half ? 1 : 0)) badCells.add(`${r},${c}`);
        }
        for (let r = 0; r < n - 2; r++) {
          if (board[r][c] !== -1 && board[r][c] === board[r + 1][c] && board[r][c] === board[r + 2][c]) {
            badCells.add(`${r},${c}`); badCells.add(`${r + 1},${c}`); badCells.add(`${r + 2},${c}`);
          }
        }
      }

      puzzle.hSigns.forEach((sg) => {
        const a = board[sg.r][sg.c], b = board[sg.r][sg.c + 1];
        if (a !== -1 && b !== -1) {
          const ok = sg.s === "=" ? a === b : a !== b;
          if (!ok) {
            badH.add(`${sg.r},${sg.c}`);
            badCells.add(`${sg.r},${sg.c}`);
            badCells.add(`${sg.r},${sg.c + 1}`);
          }
        }
      });

      puzzle.vSigns.forEach((sg) => {
        const a = board[sg.r][sg.c], b = board[sg.r + 1][sg.c];
        if (a !== -1 && b !== -1) {
          const ok = sg.s === "=" ? a === b : a !== b;
          if (!ok) {
            badV.add(`${sg.r},${sg.c}`);
            badCells.add(`${sg.r},${sg.c}`);
            badCells.add(`${sg.r + 1},${sg.c}`);
          }
        }
      });

      return { badCells, badH, badV, filled };
    }

    function render() {
      const { badCells, badH, badV, filled } = evaluate();
      container.querySelectorAll(".sm-cell").forEach((el) => {
        const r = Number(el.dataset.r), c = Number(el.dataset.c);
        const v = board[r][c];
        el.classList.toggle("is-sun", v === 1);
        el.classList.toggle("is-moon", v === 0);
        el.classList.toggle("is-bad", badCells.has(`${r},${c}`));
        el.textContent = v === 1 ? "☀️" : v === 0 ? "🌙" : "";
      });
      container.querySelectorAll(".sm-hbadge").forEach((el) => {
        el.classList.toggle("is-bad", badH.has(el.dataset.k));
      });
      container.querySelectorAll(".sm-vbadge").forEach((el) => {
        el.classList.toggle("is-bad", badV.has(el.dataset.k));
      });

      const prog = container.querySelector(".sm-prog");
      if (prog) prog.textContent = `${filled} / ${n * n}`;

      if (!solved && filled === n * n && badCells.size === 0) {
        solved = true;
        clearInterval(timerId);
        const stats = recordSolve("sunmoon", puzzle.id, seconds);
        const previewRow = board[0].map((v) => (v === 1 ? "☀️" : "🌙")).join("");
        const shareText = `☀️🌙 SunMoon #${String(puzzle.puzzleNumber).padStart(2, "0")} (${n}×${n} ${puzzle.difficulty})\n⏱️ ${fmtTime(seconds)} | 💡 ${hintsUsed} hints | 🔥 Streak: ${stats.streak}\n${previewRow}\nPlay free: https://play.meloza.app`;
        const fb = container.querySelector(".mp-feedback");
        fb.className = "mp-feedback is-win";
        fb.innerHTML = `
          <div><strong>✨ Perfect Balance!</strong> Solved ${n}×${n} SunMoon in ${fmtTime(seconds)}.</div>
          <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
            <button type="button" class="mp-btn-primary mp-share-btn">📋 Copy Emoji Share Card</button>
            ${opts.nextUrl ? `<a class="mp-btn-ghost" href="${opts.nextUrl}">Next SunMoon →</a>` : ""}
          </div>
        `;
        fb.querySelector(".mp-share-btn").addEventListener("click", (e) => copyShare(shareText, e.target));
      }
    }

    function setCell(r, c, forceVal) {
      if (solved || locked.has(`${r},${c}`)) return;
      startTimer();
      history.push(JSON.stringify(board));
      if (history.length > 80) history.shift();
      const cur = board[r][c];
      board[r][c] = forceVal !== undefined ? forceVal : (cur === -1 ? 1 : cur === 1 ? 0 : -1);
      render();
    }

    const hMap = new Map(puzzle.hSigns.map((sg) => [`${sg.r},${sg.c}`, sg.s]));
    const vMap = new Map(puzzle.vSigns.map((sg) => [`${sg.r},${sg.c}`, sg.s]));
    let cellsHtml = "";
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        const isLocked = locked.has(`${r},${c}`);
        const hSign = hMap.get(`${r},${c}`);
        const vSign = vMap.get(`${r},${c}`);
        cellsHtml += `<div class="sm-wrap-cell">
          <button type="button" class="sm-cell ${isLocked ? "is-locked" : ""}" data-r="${r}" data-c="${c}" ${isLocked ? "disabled" : ""} aria-label="Row ${r + 1} Col ${c + 1}"></button>
          ${hSign ? `<span class="sm-badge sm-hbadge" data-k="${r},${c}">${hSign === "x" ? "×" : "="}</span>` : ""}
          ${vSign ? `<span class="sm-badge sm-vbadge" data-k="${r},${c}">${vSign === "x" ? "×" : "="}</span>` : ""}
        </div>`;
      }
    }

    container.innerHTML = `
      <div class="mp-game-shell">
        <div class="mp-topbar">
          <div>
            <span class="mp-pill">SunMoon Balance (Tango)</span>
            <span class="mp-pill mp-pill-diff">${puzzle.difficulty.toUpperCase()} · ${n}×${n}</span>
            <h2 class="mp-game-title">${puzzle.title}</h2>
          </div>
          <div class="mp-controls">
            <span class="sm-prog mp-pill">0 / ${n * n}</span>
            <span class="mp-timer">00:00</span>
            <button type="button" class="mp-btn-ghost mp-undo">Undo</button>
            <button type="button" class="mp-btn-ghost mp-hint">Hint</button>
            <button type="button" class="mp-btn-ghost mp-reset">Reset</button>
          </div>
        </div>
        <p class="mp-story">Fill each square with <strong>☀️</strong> or <strong>🌙</strong>: equal counts (${half} each) per row &amp; column, no 3 identical symbols in a row, <strong>=</strong> means same, <strong>×</strong> means opposite. Tap to cycle (right-click for 🌙).</p>
        <div class="sm-stage">
          <div class="sm-board" style="grid-template-columns: repeat(${n}, minmax(40px, 56px));">${cellsHtml}</div>
          <div class="mp-feedback" aria-live="polite" style="width:100%;max-width:480px;text-align:center;"></div>
        </div>
      </div>
    `;

    container.querySelectorAll(".sm-cell").forEach((el) => {
      el.addEventListener("click", () => setCell(Number(el.dataset.r), Number(el.dataset.c)));
      el.addEventListener("contextmenu", (e) => {
        e.preventDefault();
        const r = Number(el.dataset.r), c = Number(el.dataset.c);
        setCell(r, c, board[r][c] === 0 ? -1 : 0);
      });
    });

    container.querySelector(".mp-undo").addEventListener("click", () => {
      if (!history.length) return;
      board = JSON.parse(history.pop());
      render();
    });
    container.querySelector(".mp-reset").addEventListener("click", () => {
      history.push(JSON.stringify(board));
      board = Array.from({ length: n }, (_, r) =>
        Array.from({ length: n }, (_, c) => (locked.has(`${r},${c}`) ? locked.get(`${r},${c}`) : -1))
      );
      render();
    });
    container.querySelector(".mp-hint").addEventListener("click", () => {
      if (solved) return;
      startTimer();
      hintsUsed++;
      for (let r = 0; r < n; r++) {
        for (let c = 0; c < n; c++) {
          if (!locked.has(`${r},${c}`) && board[r][c] !== puzzle.solution[r][c]) {
            setCell(r, c, puzzle.solution[r][c]);
            return;
          }
        }
      }
    });

    render();
  }

  return { mountClueGrid, mountCrownGrid, mountPicGrid, mountSunMoon, getStats };
})();
