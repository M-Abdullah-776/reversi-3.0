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
    alex: { key: "alex", name: "Alex", title: "Beginner (Depth 1)" },
    bill: { key: "bill", name: "Bill", title: "Intermediate (Alpha-Beta Depth 3)" },
    sophia: { key: "sophia", name: "Sophia", title: "Advanced (IDS Alpha-Beta Depth 5)" },
    aria: { key: "aria", name: "Aria", title: "Master (GA-Tuned Alpha-Beta Depth 6)" },
  };

  function avatarSvg(character) {
    switch ((character || "you").toLowerCase()) {
      case "bill":
        return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
          <circle cx="14" cy="34" r="5" fill="#D8AE8E" stroke="#2A2018" stroke-width="2"/>
          <circle cx="50" cy="34" r="5" fill="#D8AE8E" stroke="#2A2018" stroke-width="2"/>
          <ellipse cx="32" cy="34" rx="18" ry="20" fill="#D8AE8E" stroke="#2A2018" stroke-width="2"/>
          <path d="M13 28 C14 10, 50 10, 51 28 C44 19, 36 22, 32 18 C28 22, 20 19, 13 28 Z" fill="#4E3524" stroke="#24160E" stroke-width="2"/>
          <path d="M21 27 L29 28 M35 28 L43 27" stroke="#3B2719" stroke-width="2.4" stroke-linecap="round"/>
          <circle cx="25" cy="32" r="2.4" fill="#1E1E1E"/>
          <circle cx="39" cy="32" r="2.4" fill="#1E1E1E"/>
          <path d="M21 43 Q27 37 32 40 Q37 37 43 43 Q37 45 32 42 Q27 45 21 43 Z" fill="#4E3524" stroke="#24160E" stroke-width="1.6"/>
          <path d="M27 47 Q32 51 37 47" fill="none" stroke="#2A1D14" stroke-width="2" stroke-linecap="round"/>
        </svg>`;
      case "alex":
        return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
          <circle cx="14" cy="34" r="5" fill="#ECC3A3" stroke="#2A2018" stroke-width="2"/>
          <circle cx="50" cy="34" r="5" fill="#ECC3A3" stroke="#2A2018" stroke-width="2"/>
          <ellipse cx="32" cy="34" rx="18" ry="20" fill="#ECC3A3" stroke="#2A2018" stroke-width="2"/>
          <polygon points="14,25 19,10 27,16 35,9 44,15 50,25 32,22" fill="#2C2C34" stroke="#16161B" stroke-width="2"/>
          <ellipse cx="25" cy="32" rx="5.5" ry="4.2" fill="#EAF6FF" stroke="#222" stroke-width="2"/>
          <ellipse cx="39" cy="32" rx="5.5" ry="4.2" fill="#EAF6FF" stroke="#222" stroke-width="2"/>
          <line x1="30.5" y1="32" x2="33.5" y2="32" stroke="#222" stroke-width="2"/>
          <circle cx="25" cy="32" r="2" fill="#1E1E1E"/>
          <circle cx="39" cy="32" r="2" fill="#1E1E1E"/>
          <path d="M25 44 Q32 50 39 44" fill="none" stroke="#2A1D14" stroke-width="2" stroke-linecap="round"/>
        </svg>`;
      case "sophia":
        return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
          <ellipse cx="32" cy="33" rx="22" ry="22" fill="#8E3B2E" stroke="#3F1913" stroke-width="2"/>
          <ellipse cx="32" cy="35" rx="17" ry="19" fill="#E9BEA0" stroke="#2A2018" stroke-width="2"/>
          <path d="M14 27 C17 11, 47 11, 50 27 C42 20, 22 20, 14 27 Z" fill="#9E4234" stroke="#3F1913" stroke-width="1.8"/>
          <circle cx="25" cy="33" r="2.3" fill="#1E1E1E"/>
          <circle cx="39" cy="33" r="2.3" fill="#1E1E1E"/>
          <path d="M25 44 Q32 49 39 44" fill="none" stroke="#7A2424" stroke-width="2.2" stroke-linecap="round"/>
        </svg>`;
      case "aria":
        return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
          <ellipse cx="32" cy="32" rx="22" ry="21" fill="#243B6B" stroke="#101B36" stroke-width="2"/>
          <ellipse cx="32" cy="35" rx="17" ry="19" fill="#E5B996" stroke="#2A2018" stroke-width="2"/>
          <path d="M14 27 C17 11, 47 11, 50 27 C42 19, 22 19, 14 27 Z" fill="#243B6B" stroke="#101B36" stroke-width="1.8"/>
          <path d="M17 22 Q32 14 47 22" fill="none" stroke="#F4C430" stroke-width="3" stroke-linecap="round"/>
          <circle cx="25" cy="33" r="2.3" fill="#1E1E1E"/>
          <circle cx="39" cy="33" r="2.3" fill="#1E1E1E"/>
          <path d="M26 44 Q32 49 38 44" fill="none" stroke="#2A1D14" stroke-width="2" stroke-linecap="round"/>
        </svg>`;
      case "player2":
        return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
          <circle cx="14" cy="35" r="5" fill="#DFB48E" stroke="#2A2018" stroke-width="2"/>
          <circle cx="50" cy="35" r="5" fill="#DFB48E" stroke="#2A2018" stroke-width="2"/>
          <ellipse cx="32" cy="35" rx="18" ry="19" fill="#DFB48E" stroke="#2A2018" stroke-width="2"/>
          <path d="M13 24 C15 9, 49 9, 51 24 Z" fill="#2E6DA4" stroke="#14324D" stroke-width="2"/>
          <rect x="13" y="21" width="40" height="4.5" rx="2" fill="#1F4E78" stroke="#14324D" stroke-width="1.6"/>
          <circle cx="25" cy="34" r="2.3" fill="#1E1E1E"/>
          <circle cx="39" cy="34" r="2.3" fill="#1E1E1E"/>
          <path d="M24 44 Q32 50 40 44" fill="none" stroke="#231F20" stroke-width="2" stroke-linecap="round"/>
        </svg>`;
      default:
        return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
          <circle cx="14" cy="35" r="5" fill="#E3BA96" stroke="#2A2018" stroke-width="2"/>
          <circle cx="50" cy="35" r="5" fill="#E3BA96" stroke="#2A2018" stroke-width="2"/>
          <ellipse cx="32" cy="35" rx="18" ry="19" fill="#E3BA96" stroke="#2A2018" stroke-width="2"/>
          <path d="M13 25 C15 9, 49 9, 51 25 Z" fill="#F0C23C" stroke="#5B4411" stroke-width="2"/>
          <line x1="23" y1="20" x2="41" y2="20" stroke="#C9981B" stroke-width="2"/>
          <circle cx="25" cy="34" r="2.3" fill="#1E1E1E"/>
          <circle cx="39" cy="34" r="2.3" fill="#1E1E1E"/>
          <path d="M23 44 Q32 51 41 44" fill="none" stroke="#231F20" stroke-width="2" stroke-linecap="round"/>
        </svg>`;
    }
  }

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
    humanName: "You",
    profileKey: "bill",
    multiplayer: false,
    showValidHints: true,
    showFolHint: false,
    timerEnabled: true,
    gameStarted: false,
    turnSecondsLeft: 30,
    aiThinking: false,
    gameOver: false,
    gameOverRecorded: false,
    lastMove: null,
    flippedSet: new Set(),
    folRecommended: null,
    stats: loadStats(),
    gameGeneration: 0,
    timerId: null,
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
    opponentDiscBadge: document.getElementById("opponent-disc-badge"),
    opponentScore: document.getElementById("opponent-score"),
    humanAvatar: document.getElementById("human-avatar"),
    humanName: document.getElementById("human-name"),
    humanDiscBadge: document.getElementById("human-disc-badge"),
    humanScore: document.getElementById("human-score"),
    btnModeToggle: document.getElementById("btn-mode-toggle"),
    btnMultiplayerNav: document.getElementById("btn-multiplayer-nav"),
    btnFolHint: document.getElementById("btn-fol-hint"),
    modalBackdrop: document.getElementById("modal-backdrop"),
    modalTitle: document.getElementById("modal-title"),
    modalBody: document.getElementById("modal-body"),
  };

  async function checkBackendHealth() {
    const api = getApiBaseUrl();
    if (!api) {
      el.serverStatus.textContent = "Set API URL in Options";
      el.serverStatus.className = "server-pill offline";
      return;
    }
    el.serverStatus.textContent = "Waking AI...";
    el.serverStatus.className = "server-pill connecting";
    try {
      const res = await fetch(`${api}/health`, { method: "GET" });
      if (!res.ok) throw new Error("Health check failed");
      el.serverStatus.textContent = "AI Server Online";
      el.serverStatus.className = "server-pill online";
    } catch {
      el.serverStatus.textContent = "AI Server Sleeping";
      el.serverStatus.className = "server-pill offline";
    }
  }

  function renderTimer() {
    if (!state.timerEnabled) {
      el.timerBadge.textContent = "Time: Off";
      el.timerBadge.className = "timer-text";
      return;
    }
    el.timerBadge.textContent = `Time: ${state.turnSecondsLeft}s`;
    el.timerBadge.className =
      state.gameStarted && state.turnSecondsLeft <= 7 ? "timer-text warn" : "timer-text";
  }

  function stopTimer() {
    if (state.timerId) {
      clearInterval(state.timerId);
      state.timerId = null;
    }
  }

  function resetTimerIdle() {
    stopTimer();
    state.turnSecondsLeft = 30;
    renderTimer();
  }

  function startTimer() {
    stopTimer();
    state.turnSecondsLeft = 30;
    renderTimer();
    if (!state.timerEnabled || !state.gameStarted || state.gameOver || state.aiThinking) {
      return;
    }
    state.timerId = setInterval(() => {
      if (
        !state.gameStarted ||
        state.gameOver ||
        state.aiThinking ||
        !el.modalBackdrop.classList.contains("hidden")
      ) {
        return;
      }
      state.turnSecondsLeft = Math.max(0, state.turnSecondsLeft - 1);
      renderTimer();
      if (state.turnSecondsLeft <= 0) {
        stopTimer();
        handleTurnTimeout();
      }
    }, 1000);
  }

  function handleTurnTimeout() {
    const moves = Array.from(getValidMoves(state.grid, state.currentPlayer).keys());
    if (moves.length === 0) return;
    const [r, c] = moves[0].split(",").map(Number);
    applyLocalOrRemoteMove(r, c, true);
  }

  function updatePlayerBars() {
    const { black, white } = countDiscs(state.grid);
    const oppColor = -state.humanColor;
    const prof = PROFILES[state.profileKey];

    if (state.multiplayer) {
      el.opponentAvatar.innerHTML = avatarSvg("player2");
      el.opponentName.textContent = "Player 2";
      el.humanAvatar.innerHTML = avatarSvg("you");
      el.humanName.textContent = "Player 1";
      el.btnModeToggle.textContent = "Single Player";
    } else {
      el.opponentAvatar.innerHTML = avatarSvg(state.profileKey);
      el.opponentName.textContent = prof.name;
      el.humanAvatar.innerHTML = avatarSvg("you");
      el.humanName.textContent = state.humanName || "You";
      el.btnModeToggle.textContent = "Multiplayer";
    }

    el.humanDiscBadge.className = `disc-score-badge ${state.humanColor === BLACK ? "black" : "white"}`;
    el.opponentDiscBadge.className = `disc-score-badge ${oppColor === BLACK ? "black" : "white"}`;
    el.humanScore.textContent = state.humanColor === BLACK ? black : white;
    el.opponentScore.textContent = oppColor === BLACK ? black : white;

    el.btnMultiplayerNav.classList.toggle("active", state.multiplayer);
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
      const pLabel = state.currentPlayer === state.humanColor ? "Player 1" : "Player 2";
      el.statusLine.textContent = `${passedMsg}${pLabel}'s turn (${turnName}).`;
    } else if (state.currentPlayer === state.humanColor) {
      el.statusLine.textContent = `${passedMsg}Your turn.`;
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

    // Timer only begins counting once the user starts playing the game
    state.gameStarted = true;
    state.folRecommended = null;
    el.folBanner.classList.add("hidden");
    renderBoard();

    if (timedOut) {
      el.metricsLine.textContent = "Turn timer expired — auto-played legal move.";
    } else if (state.multiplayer) {
      el.metricsLine.textContent = "";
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
      el.statusLine.textContent = "Set Render Backend URL in Options (or use Multiplayer).";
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

      el.serverStatus.textContent = "AI Server Online";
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
        el.metricsLine.textContent = `${PROFILES[state.profileKey].name}: ${data.coord || "Pass"} | Depth ${data.metrics.completed_depth} | Nodes ${data.metrics.nodes_expanded} | Pruned ${data.metrics.pruned_branches} | ${data.metrics.elapsed_ms} ms | ${rules}`;
      }

      state.aiThinking = false;
      const passedMsg = data.passed && !data.game_over ? "You had no moves — AI plays again! " : "";
      checkGameOverAndStatus(passedMsg);
      renderBoard();

      if (!state.gameOver && state.currentPlayer !== state.humanColor) {
        await triggerAiMove();
      } else if (!state.gameOver && state.gameStarted) {
        startTimer();
        if (state.showFolHint) refreshFolHint();
      }
    } catch (err) {
      if (gen !== state.gameGeneration) return;
      state.aiThinking = false;
      el.serverStatus.textContent = "AI Server Offline";
      el.serverStatus.className = "server-pill offline";
      el.statusLine.textContent = "Could not reach Render AI server — check Options.";
      el.metricsLine.textContent = `API error: ${err.message}`;
      renderBoard();
    }
  }

  function newGame() {
    state.gameGeneration++;
    state.grid = createInitialGrid();
    state.currentPlayer = BLACK;
    state.gameStarted = false;
    state.aiThinking = false;
    state.gameOver = false;
    state.gameOverRecorded = false;
    state.lastMove = null;
    state.flippedSet = new Set();
    state.folRecommended = null;
    el.folBanner.classList.add("hidden");
    resetTimerIdle();
    el.metricsLine.textContent = "Make your first move to start the timer.";
    checkGameOverAndStatus();
    renderBoard();

    if (!state.multiplayer && state.currentPlayer !== state.humanColor) {
      state.gameStarted = true;
      triggerAiMove();
    } else if (state.showFolHint) {
      refreshFolHint();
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

  function showChangePlayerModal() {
    openModal(
      "Change Player & Opponent",
      `
        <div class="form-group">
          <label for="cp-name">Your Name</label>
          <input id="cp-name" type="text" value="${state.humanName}" maxlength="18" />
        </div>
        <div class="form-group">
          <label for="cp-profile">AI Opponent</label>
          <select id="cp-profile">
            ${Object.values(PROFILES)
              .map(
                (p) =>
                  `<option value="${p.key}" ${p.key === state.profileKey ? "selected" : ""}>${p.name} — ${p.title}</option>`
              )
              .join("")}
          </select>
        </div>
        <div class="form-group">
          <label for="cp-color">Your Disc Color</label>
          <select id="cp-color">
            <option value="1" ${state.humanColor === BLACK ? "selected" : ""}>Black (Moves First)</option>
            <option value="-1" ${state.humanColor === WHITE ? "selected" : ""}>White (Moves Second)</option>
          </select>
        </div>
        <div style="display:flex;gap:8px;justify-content:flex-end;margin-top:14px;">
          <button id="cp-cancel" class="btn-secondary" type="button">Cancel</button>
          <button id="cp-save" class="btn-primary" type="button">Apply</button>
        </div>
      `
    );

    document.getElementById("cp-cancel").onclick = closeModal;
    document.getElementById("cp-save").onclick = () => {
      const newName = document.getElementById("cp-name").value.trim() || "You";
      const newProfile = document.getElementById("cp-profile").value;
      const newColor = Number(document.getElementById("cp-color").value);
      const colorChanged = newColor !== state.humanColor;
      state.humanName = newName;
      state.profileKey = newProfile;
      state.humanColor = newColor;
      state.multiplayer = false;
      closeModal();
      if (colorChanged) newGame();
      else renderBoard();
    };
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
        <label class="check-row"><input id="opt-hints" type="checkbox" ${state.showValidHints ? "checked" : ""}/> Show valid move rings</label>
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

      if (colorChanged) {
        newGame();
      } else {
        renderBoard();
        if (!state.timerEnabled) resetTimerIdle();
        else if (state.gameStarted) startTimer();
        else renderTimer();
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

  function toggleMultiplayer() {
    state.multiplayer = !state.multiplayer;
    newGame();
  }

  document.getElementById("btn-new-game").onclick = newGame;
  document.getElementById("btn-options").onclick = showOptionsModal;
  document.getElementById("btn-change-player").onclick = showChangePlayerModal;
  document.getElementById("btn-mode-toggle").onclick = toggleMultiplayer;
  document.getElementById("btn-multiplayer-nav").onclick = toggleMultiplayer;
  document.getElementById("btn-stats").onclick = showStatsModal;
  document.getElementById("modal-close").onclick = closeModal;
  el.modalBackdrop.onclick = (e) => {
    if (e.target === el.modalBackdrop) closeModal();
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
