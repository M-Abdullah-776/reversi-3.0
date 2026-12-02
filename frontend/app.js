(() => {
  const EMPTY = 0;
  const BLACK = 1;
  const WHITE = -1;
  const DIRECTIONS = [
    [-1, -1], [-1, 0], [-1, 1],
    [0, -1],           [0, 1],
    [1, -1],  [1, 0],  [1, 1],
  ];

  const PROFILES = {
    alex: { key: "alex", name: "Alex", title: "Beginner (Depth 1)", code: "AL" },
    bill: { key: "bill", name: "Bill", title: "Intermediate (Alpha-Beta Depth 3)", code: "BI" },
    sophia: { key: "sophia", name: "Sophia", title: "Advanced (IDS Alpha-Beta Depth 5)", code: "SO" },
    aria: { key: "aria", name: "Aria", title: "Master (GA-Tuned Alpha-Beta Depth 6)", code: "AR" },
  };

  const STORAGE_STATS_KEY = "skyblue_reversi_stats_v1";
  const STORAGE_API_KEY = "skyblue_reversi_api_url";

  function getApiBaseUrl() {
    const saved = (localStorage.getItem(STORAGE_API_KEY) || "").trim().replace(/\/+$/, "");
    if (saved) return saved;
    const injected = ((window.__REVERSI_CONFIG__ && window.__REVERSI_CONFIG__.API_URL) || "")
      .trim()
      .replace(/\/+$/, "");
    if (injected) return injected;
    if (location.hostname === "localhost" || location.hostname === "127.0.0.1") {
      return "http://localhost:8000";
    }
    return "";
  }

  function createInitialGrid() {
    const g = Array.from({ length: 8 }, () => Array(8).fill(EMPTY));
    g[3][3] = BLACK;
    g[3][4] = WHITE;
    g[4][3] = WHITE;
    g[4][4] = BLACK;
    return g;
  }

  function inBounds(r, c) {
    return r >= 0 && r < 8 && c >= 0 && c < 8;
  }

  function getFlips(grid, row, col, player) {
    if (!inBounds(row, col) || grid[row][col] !== EMPTY) return [];
    const opp = -player;
    const flipped = [];
    for (const [dr, dc] of DIRECTIONS) {
      const line = [];
      let r = row + dr;
      let c = col + dc;
      while (inBounds(r, c) && grid[r][c] === opp) {
        line.push([r, c]);
        r += dr;
        c += dc;
      }
      if (line.length > 0 && inBounds(r, c) && grid[r][c] === player) {
        flipped.push(...line);
      }
    }
    return flipped;
  }

  function getValidMoves(grid, player) {
    const moves = new Map();
    for (let r = 0; r < 8; r++) {
      for (let c = 0; c < 8; c++) {
        const flips = getFlips(grid, r, c, player);
        if (flips.length > 0) moves.set(`${r},${c}`, flips);
      }
    }
    return moves;
  }

  function countDiscs(grid) {
    let black = 0;
    let white = 0;
    for (const row of grid) {
      for (const cell of row) {
        if (cell === BLACK) black++;
        else if (cell === WHITE) white++;
      }
    }
    return { black, white };
  }

  function loadStats() {
    const defaults = {
      games_played: 0, wins: 0, losses: 0, draws: 0,
      highest_score: 0, total_ai_moves: 0,
      total_nodes_expanded: 0, total_branches_pruned: 0, total_ai_time_ms: 0,
    };
    try {
      return { ...defaults, ...JSON.parse(localStorage.getItem(STORAGE_STATS_KEY) || "{}") };
    } catch {
      return defaults;
    }
  }

  function saveStats(stats) {
    localStorage.setItem(STORAGE_STATS_KEY, JSON.stringify(stats));
  }

  const state = {
    grid: createInitialGrid(),
    currentPlayer: BLACK,
    humanColor: BLACK,
    profileKey: "bill",
    multiplayer: false,
    showValidHints: true,
    showFolHint: false,
    timerEnabled: true,
    turnSecondsLeft: 30,
    aiThinking: false,
    gameOver: false,
    gameOverRecorded: false,
    lastMove: null,
    flippedSet: new Set(),
    folRecommended: null,
    folSummary: "",
    stats: loadStats(),
    gameGeneration: 0,
    timerId: null,
    serverOnline: false,
  };

  const el = {
    board: document.getElementById("board"),
    statusLine: document.getElementById("status-line"),
    folBanner: document.getElementById("fol-banner"),
    metricsLine: document.getElementById("metrics-line"),
    serverStatus: document.getElementById("server-status"),
    timerBadge: document.getElementById("timer-badge"),
    opponentAvatar: document.getElementById("opponent-avatar"),
    opponentName: document.getElementById("opponent-name"),
    opponentSub: document.getElementById("opponent-subtitle"),
    opponentDisc: document.getElementById("opponent-disc-icon"),
    opponentScore: document.getElementById("opponent-score"),
    humanName: document.getElementById("human-name"),
    humanSub: document.getElementById("human-subtitle"),
    humanDisc: document.getElementById("human-disc-icon"),
    humanScore: document.getElementById("human-score"),
    btnMultiplayer: document.getElementById("btn-multiplayer"),
    btnFolHint: document.getElementById("btn-fol-hint"),
    modalBackdrop: document.getElementById("modal-backdrop"),
    modalTitle: document.getElementById("modal-title"),
    modalBody: document.getElementById("modal-body"),
  };

  async function checkBackendHealth() {
    const api = getApiBaseUrl();
    if (!api) {
      state.serverOnline = false;
      el.serverStatus.textContent = "Backend URL not set (Options -> API URL)";
      el.serverStatus.className = "server-pill offline";
      return;
    }
    el.serverStatus.textContent = "Waking AI server...";
    el.serverStatus.className = "server-pill connecting";
    try {
      const res = await fetch(`${api}/health`, { method: "GET" });
      if (!res.ok) throw new Error("Health check failed");
      state.serverOnline = true;
      el.serverStatus.textContent = "AI Server Online (Render)";
      el.serverStatus.className = "server-pill online";
    } catch {
      state.serverOnline = false;
      el.serverStatus.textContent = "AI Server Offline / Sleeping";
      el.serverStatus.className = "server-pill offline";
    }
  }

  function startTimer() {
    stopTimer();
    if (!state.timerEnabled || state.gameOver || state.aiThinking) {
      el.timerBadge.textContent = state.timerEnabled ? `${state.turnSecondsLeft}s` : "Timer Off";
      el.timerBadge.className = "timer-pill";
      return;
    }
    state.turnSecondsLeft = 30;
    renderTimer();
    state.timerId = setInterval(() => {
      if (state.gameOver || state.aiThinking || !el.modalBackdrop.classList.contains("hidden")) return;
      state.turnSecondsLeft--;
      renderTimer();
      if (state.turnSecondsLeft <= 0) {
        stopTimer();
        handleTurnTimeout();
      }
    }, 1000);
  }

  function stopTimer() {
    if (state.timerId) {
      clearInterval(state.timerId);
      state.timerId = null;
    }
  }

  function renderTimer() {
    el.timerBadge.textContent = `${state.turnSecondsLeft}s`;
    el.timerBadge.className = state.turnSecondsLeft <= 7 ? "timer-pill warn" : "timer-pill";
  }

  function handleTurnTimeout() {
    const moves = Array.from(getValidMoves(state.grid, state.currentPlayer).keys());
    if (moves.length === 0) return;
    const [r, c] = moves[0].split(",").map(Number);
    applyLocalOrRemoteMove(r, c, true);
  }

  function updatePlayerBars() {
    const { black, white } = countDiscs(state.grid);
    const aiColor = -state.humanColor;
    const prof = PROFILES[state.profileKey];

    if (state.multiplayer) {
      el.opponentAvatar.textContent = "P2";
      el.opponentName.textContent = "Player 2";
      el.opponentSub.textContent = `Playing as ${aiColor === BLACK ? "Black" : "White"}`;
      el.humanName.textContent = "Player 1";
    } else {
      el.opponentAvatar.textContent = prof.code;
      el.opponentName.textContent = prof.name;
      el.opponentSub.textContent = prof.title;
      el.humanName.textContent = "You";
    }

    el.humanSub.textContent = `Playing as ${state.humanColor === BLACK ? "Black" : "White"}`;
    el.humanDisc.className = `mini-disc ${state.humanColor === BLACK ? "black" : "white"}`;
    el.opponentDisc.className = `mini-disc ${aiColor === BLACK ? "black" : "white"}`;
    el.humanScore.textContent = state.humanColor === BLACK ? black : white;
    el.opponentScore.textContent = aiColor === BLACK ? black : white;
    el.btnMultiplayer.classList.toggle("active", state.multiplayer);
    el.btnFolHint.classList.toggle("active", state.showFolHint);
  }

  function renderBoard() {
    el.board.innerHTML = "";
    const isHumanTurn =
      !state.gameOver &&
      !state.aiThinking &&
      (state.multiplayer || state.currentPlayer === state.humanColor);
    const validMoves = isHumanTurn ? getValidMoves(state.grid, state.currentPlayer) : new Map();

    for (let r = 0; r < 8; r++) {
      for (let c = 0; c < 8; c++) {
        const cell = document.createElement("button");
        cell.type = "button";
        cell.className = "cell";
        const key = `${r},${c}`;
        const val = state.grid[r][c];
        const isValid = validMoves.has(key);

        if (state.lastMove && state.lastMove[0] === r && state.lastMove[1] === c) {
          cell.classList.add("last-move");
        }
        if (
          state.showFolHint &&
          state.folRecommended &&
          state.folRecommended[0] === r &&
          state.folRecommended[1] === c
        ) {
          cell.classList.add("fol-best");
        }

        if (val !== EMPTY) {
          const disc = document.createElement("span");
          disc.className = `disc ${val === BLACK ? "black" : "white"}`;
          if (state.flippedSet.has(key)) disc.classList.add("flipped");
          cell.appendChild(disc);
        } else if (isValid) {
          cell.classList.add("valid");
          if (state.showValidHints) {
            const dot = document.createElement("span");
            dot.className = "hint-dot";
            cell.appendChild(dot);
          }
          cell.addEventListener("click", () => applyLocalOrRemoteMove(r, c, false));
        }

        el.board.appendChild(cell);
      }
    }
    updatePlayerBars();
  }

  function checkGameOverAndStatus(passedMsg = "") {
    const blackMoves = getValidMoves(state.grid, BLACK).size;
    const whiteMoves = getValidMoves(state.grid, WHITE).size;
    if (blackMoves === 0 && whiteMoves === 0) {
      state.gameOver = true;
      stopTimer();
      const { black, white } = countDiscs(state.grid);
      const myScore = state.humanColor === BLACK ? black : white;
      const oppScore = state.humanColor === BLACK ? white : black;

      if (!state.multiplayer && !state.gameOverRecorded) {
        state.gameOverRecorded = true;
        state.stats.games_played++;
        state.stats.highest_score = Math.max(state.stats.highest_score, myScore);
        if (myScore > oppScore) state.stats.wins++;
        else if (myScore < oppScore) state.stats.losses++;
        else state.stats.draws++;
        saveStats(state.stats);
      }

      if (black === white) el.statusLine.textContent = `Draw! (${black} - ${white})`;
      else if (state.multiplayer) {
        el.statusLine.textContent = `${black > white ? "Black" : "White"} wins (${black} - ${white})!`;
      } else {
        el.statusLine.textContent =
          myScore > oppScore
            ? `You Win! (${myScore} - ${oppScore})`
            : `${PROFILES[state.profileKey].name} Wins (${oppScore} - ${myScore})`;
      }
      return true;
    }

    const turnName = state.currentPlayer === BLACK ? "Black" : "White";
    if (state.multiplayer) {
      el.statusLine.textContent = `${passedMsg}${turnName}'s turn`;
    } else if (state.currentPlayer === state.humanColor) {
      el.statusLine.textContent = `${passedMsg}Your turn (${turnName})`;
    } else {
      el.statusLine.textContent = `${passedMsg}${PROFILES[state.profileKey].name} is thinking...`;
    }
    return false;
  }

  async function refreshFolHint() {
    if (!state.showFolHint || state.gameOver || (!state.multiplayer && state.currentPlayer !== state.humanColor)) {
      state.folRecommended = null;
      el.folBanner.classList.add("hidden");
      renderBoard();
      return;
    }
    const api = getApiBaseUrl();
    if (!api) {
      el.folBanner.textContent = "FOL Hint requires the Render Backend URL (set it in Options).";
      el.folBanner.classList.remove("hidden");
      return;
    }
    try {
      const res = await fetch(`${api}/fol-hint`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ grid: state.grid, current_player: state.currentPlayer }),
      });
      if (!res.ok) throw new Error("FOL error");
      const data = await res.json();
      if (data.recommended) {
        state.folRecommended = data.recommended.move;
        el.folBanner.innerHTML = `<strong>FOL Advisor (${data.recommended.coord}):</strong> ${data.recommended.summary} <em>[${data.recommended.matched_rules.join(", ")}]</em>`;
        el.folBanner.classList.remove("hidden");
        renderBoard();
      }
    } catch {
      el.folBanner.textContent = "Waiting for FOL Advisor from AI server...";
      el.folBanner.classList.remove("hidden");
    }
  }

  function applyLocalMove(row, col) {
    const flips = getFlips(state.grid, row, col, state.currentPlayer);
    if (flips.length === 0) return false;

    state.grid[row][col] = state.currentPlayer;
    state.flippedSet = new Set(flips.map(([fr, fc]) => `${fr},${fc}`));
    for (const [fr, fc] of flips) state.grid[fr][fc] = state.currentPlayer;
    state.lastMove = [row, col];

    const opp = -state.currentPlayer;
    let passedMsg = "";
    if (getValidMoves(state.grid, opp).size > 0) {
      state.currentPlayer = opp;
    } else if (getValidMoves(state.grid, state.currentPlayer).size > 0) {
      passedMsg = `${opp === BLACK ? "Black" : "White"} had no moves (Pass) — `;
    } else {
      state.currentPlayer = opp;
    }
    checkGameOverAndStatus(passedMsg);
    return true;
  }

  async function applyLocalOrRemoteMove(row, col, timedOut) {
    if (state.gameOver || state.aiThinking) return;
    if (!applyLocalMove(row, col)) return;

    state.folRecommended = null;
    el.folBanner.classList.add("hidden");
    renderBoard();

    if (timedOut) {
      el.metricsLine.textContent = "Turn timer expired — auto-played first legal move.";
    }

    if (!state.gameOver && !state.multiplayer && state.currentPlayer !== state.humanColor) {
      await triggerAiMove();
    } else if (!state.gameOver) {
      startTimer();
      if (state.showFolHint) refreshFolHint();
    }
  }

  async function triggerAiMove() {
    const gen = state.gameGeneration;
    const api = getApiBaseUrl();
    if (!api) {
      el.statusLine.textContent = "Set Render Backend URL in Options (or switch to Multiplayer).";
      return;
    }

    state.aiThinking = true;
    stopTimer();
    el.statusLine.textContent = `${PROFILES[state.profileKey].name} is thinking...`;
    renderBoard();

    try {
      const res = await fetch(`${api}/ai-move`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          grid: state.grid,
          current_player: state.currentPlayer,
          profile: state.profileKey,
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (gen !== state.gameGeneration) return;

      state.serverOnline = true;
      el.serverStatus.textContent = "AI Server Online (Render)";
      el.serverStatus.className = "server-pill online";

      state.grid = data.grid;
      state.currentPlayer = data.current_player ?? -state.humanColor;
      state.lastMove = data.move;
      state.flippedSet = new Set((data.flipped || []).map(([fr, fc]) => `${fr},${fc}`));

      if (data.metrics) {
        state.stats.total_ai_moves++;
        state.stats.total_nodes_expanded += data.metrics.nodes_expanded;
        state.stats.total_branches_pruned += data.metrics.pruned_branches;
        state.stats.total_ai_time_ms += data.metrics.elapsed_ms;
        saveStats(state.stats);

        const rules = (data.metrics.fol_rules || []).slice(0, 3).join(", ") || "Heuristic";
        el.metricsLine.textContent = `${PROFILES[state.profileKey].name} played ${data.coord || "Pass"} | Depth ${data.metrics.completed_depth} | Nodes ${data.metrics.nodes_expanded} | Pruned ${data.metrics.pruned_branches} | ${data.metrics.elapsed_ms} ms | ${rules}`;
      }

      state.aiThinking = false;
      const passedMsg = data.passed && !data.game_over ? "You had no moves — AI plays again! " : "";
      checkGameOverAndStatus(passedMsg);
      renderBoard();

      if (!state.gameOver && state.currentPlayer !== state.humanColor) {
        await triggerAiMove();
      } else if (!state.gameOver) {
        startTimer();
        if (state.showFolHint) refreshFolHint();
      }
    } catch (err) {
      if (gen !== state.gameGeneration) return;
      state.aiThinking = false;
      state.serverOnline = false;
      el.serverStatus.textContent = "AI Server Error / Waking Up";
      el.serverStatus.className = "server-pill offline";
      el.statusLine.textContent = "Could not reach Render AI server — click Retry or check Options.";
      el.metricsLine.textContent = `API error: ${err.message}`;
      renderBoard();
    }
  }

  function newGame() {
    state.gameGeneration++;
    state.grid = createInitialGrid();
    state.currentPlayer = BLACK;
    state.aiThinking = false;
    state.gameOver = false;
    state.gameOverRecorded = false;
    state.lastMove = null;
    state.flippedSet = new Set();
    state.folRecommended = null;
    el.folBanner.classList.add("hidden");
    el.metricsLine.textContent = "New game started — Black moves first.";
    checkGameOverAndStatus();
    renderBoard();

    if (!state.multiplayer && state.currentPlayer !== state.humanColor) {
      triggerAiMove();
    } else {
      startTimer();
      if (state.showFolHint) refreshFolHint();
    }
  }

  function openModal(title, html) {
    el.modalTitle.textContent = title;
    el.modalBody.innerHTML = html;
    el.modalBackdrop.classList.remove("hidden");
  }

  function closeModal() {
    el.modalBackdrop.classList.add("hidden");
  }

  function showOptionsModal() {
    const currentApi = getApiBaseUrl();
    openModal(
      "Game & Server Options",
      `
        <div class="form-group">
          <label for="opt-profile">AI Opponent</label>
          <select id="opt-profile">
            ${Object.values(PROFILES)
              .map(
                (p) =>
                  `<option value="${p.key}" ${p.key === state.profileKey ? "selected" : ""}>${p.name} — ${p.title}</option>`
              )
              .join("")}
          </select>
        </div>
        <div class="form-group">
          <label for="opt-color">Your Disc Color</label>
          <select id="opt-color">
            <option value="1" ${state.humanColor === BLACK ? "selected" : ""}>Black (Moves First)</option>
            <option value="-1" ${state.humanColor === WHITE ? "selected" : ""}>White (Moves Second)</option>
          </select>
        </div>
        <div class="form-group">
          <label for="opt-api">Render Backend API URL</label>
          <input id="opt-api" type="url" placeholder="https://reversi-3-0-api.onrender.com" value="${currentApi}" />
        </div>
        <label class="check-row"><input id="opt-hints" type="checkbox" ${state.showValidHints ? "checked" : ""}/> Show valid move dots</label>
        <label class="check-row"><input id="opt-fol" type="checkbox" ${state.showFolHint ? "checked" : ""}/> Show live FOL Strategic Hint</label>
        <label class="check-row"><input id="opt-timer" type="checkbox" ${state.timerEnabled ? "checked" : ""}/> Enable 30s turn timer</label>
        <div style="display:flex;gap:8px;justify-content:flex-end;margin-top:14px;">
          <button id="opt-cancel" class="btn-secondary" type="button">Cancel</button>
          <button id="opt-save" class="btn-primary" type="button">Save & Apply</button>
        </div>
      `
    );

    document.getElementById("opt-cancel").onclick = closeModal;
    document.getElementById("opt-save").onclick = () => {
      const newProfile = document.getElementById("opt-profile").value;
      const newColor = Number(document.getElementById("opt-color").value);
      const newApi = document.getElementById("opt-api").value.trim().replace(/\/+$/, "");
      state.profileKey = newProfile;
      state.showValidHints = document.getElementById("opt-hints").checked;
      state.showFolHint = document.getElementById("opt-fol").checked;
      state.timerEnabled = document.getElementById("opt-timer").checked;

      if (newApi) localStorage.setItem(STORAGE_API_KEY, newApi);
      else localStorage.removeItem(STORAGE_API_KEY);

      const colorChanged = newColor !== state.humanColor;
      state.humanColor = newColor;
      closeModal();
      checkBackendHealth();

      if (colorChanged) newGame();
      else {
        renderBoard();
        startTimer();
        if (state.showFolHint) refreshFolHint();
        else {
          state.folRecommended = null;
          el.folBanner.classList.add("hidden");
        }
      }
    };
  }

  function showStatsModal() {
    const s = state.stats;
    const winRate = s.games_played ? ((s.wins / s.games_played) * 100).toFixed(1) : "0.0";
    const avgNodes = s.total_ai_moves ? Math.round(s.total_nodes_expanded / s.total_ai_moves) : 0;
    const totalEval = s.total_nodes_expanded + s.total_branches_pruned;
    const pruneRate = totalEval ? ((s.total_branches_pruned / totalEval) * 100).toFixed(1) : "0.0";

    openModal(
      "Statistics & AI Telemetry",
      `
        <div class="stats-grid">
          <div class="stat-box"><div class="k">Games Played</div><div class="v">${s.games_played}</div></div>
          <div class="stat-box"><div class="k">Win Rate</div><div class="v">${winRate}%</div></div>
          <div class="stat-box"><div class="k">W / L / D</div><div class="v">${s.wins} / ${s.losses} / ${s.draws}</div></div>
          <div class="stat-box"><div class="k">Highest Score</div><div class="v">${s.highest_score}</div></div>
          <div class="stat-box"><div class="k">Avg Nodes / AI Move</div><div class="v">${avgNodes}</div></div>
          <div class="stat-box"><div class="k">Alpha-Beta Pruning</div><div class="v">${pruneRate}%</div></div>
        </div>
        <div style="display:flex;justify-content:flex-end;gap:8px;">
          <button id="stats-reset" class="btn-secondary" type="button">Reset Stats</button>
          <button id="stats-close" class="btn-primary" type="button">Close</button>
        </div>
      `
    );
    document.getElementById("stats-close").onclick = closeModal;
    document.getElementById("stats-reset").onclick = () => {
      localStorage.removeItem(STORAGE_STATS_KEY);
      state.stats = loadStats();
      showStatsModal();
    };
  }

  document.getElementById("btn-new-game").onclick = newGame;
  document.getElementById("btn-options").onclick = showOptionsModal;
  document.getElementById("btn-change-opponent").onclick = showOptionsModal;
  document.getElementById("btn-stats").onclick = showStatsModal;
  document.getElementById("modal-close").onclick = closeModal;
  el.modalBackdrop.onclick = (e) => {
    if (e.target === el.modalBackdrop) closeModal();
  };

  document.getElementById("btn-multiplayer").onclick = () => {
    state.multiplayer = !state.multiplayer;
    newGame();
  };

  document.getElementById("btn-swap-color").onclick = () => {
    state.humanColor = -state.humanColor;
    newGame();
  };

  document.getElementById("btn-fol-hint").onclick = () => {
    state.showFolHint = !state.showFolHint;
    updatePlayerBars();
    if (state.showFolHint) refreshFolHint();
    else {
      state.folRecommended = null;
      el.folBanner.classList.add("hidden");
      renderBoard();
    }
  };

  document.getElementById("btn-rules").onclick = () =>
    openModal(
      "Official Reversi Rules",
      `<p><strong>1. Setup:</strong> Black moves first on an 8×8 board with 4 center discs.</p>
       <p><strong>2. Outflanking:</strong> Place a disc so one or more opponent discs sit in a straight line (horizontal, vertical, or diagonal) between your new disc and an existing disc of your color. All bracketed discs flip to your color.</p>
       <p><strong>3. Pass & End:</strong> If a player has no legal move, their turn passes automatically. The game ends when neither player can move; highest disc count wins.</p>`
    );

  document.getElementById("btn-about").onclick = () =>
    openModal(
      "About SkyBlue Reversi 3.0",
      `<p><strong>SkyBlue Reversi 3.0</strong> combines a Vercel web frontend with a Render FastAPI AI backend powered by:</p>
       <ul>
         <li><strong>Minimax + Alpha-Beta Pruning + Iterative Deepening</strong></li>
         <li><strong>First-Order Logic (FOL)</strong> strategic move ordering & live hints</li>
         <li><strong>Genetic Algorithm (GA)</strong> tuned heuristic weights for Master opponent <strong>Aria</strong></li>
       </ul>`
    );

  checkBackendHealth();
  newGame();
})();
