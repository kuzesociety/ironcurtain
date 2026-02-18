document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('execId').innerText = Math.random().toString(36).substring(7).toUpperCase();

    const gamesList = document.getElementById('gamesList');
    const analysisArea = document.getElementById('analysisArea');
    const loader = document.getElementById('loader');

    // State
    let allGames = [];
    let selectedDate = null;
    let cart = []; // Shopping Cart
    let gameCache = {}; // Cache for game analysis

    // Load Games on Start
    loadGames();

    // Global Click Listener for Search Dropdowns
    document.addEventListener('click', (e) => {
        const searchResults = document.querySelectorAll('[id$="-results"]');
        searchResults.forEach(results => {
            if (!results.classList.contains('hidden')) {
                // If click is outside the results AND outside the input
                const wrapper = results.parentElement;
                if (!wrapper.contains(e.target)) {
                    results.classList.add('hidden');
                }
            }
        });
    });

    async function loadGames() {
        try {
            const res = await fetch('/api/games');
            allGames = await res.json();

            // Extract unique dates
            const dates = [...new Set(allGames.map(g => g.date))];
            if (!selectedDate && dates.length > 0) selectedDate = dates[0];

            renderDateTabs(dates);
            renderGames();

            // Start Prefetching after games are loaded
            prefetchGames(allGames);

        } catch (e) {
            console.error("Failed to load games", e);
        }
    }

    // Prefetching Logic
    async function prefetchGames(games) {
        console.log("Starting background prefetch...");
        const concurrencyLimit = 2; // Run 2 requests at a time
        let index = 0;

        async function worker() {
            while (index < games.length) {
                const game = games[index++];
                // Skip if already cached or if generic date mismatch (though we prefetch all)
                if (gameCache[game.game_id]) continue;

                try {
                    // Mark as loading promise
                    gameCache[game.game_id] = fetch(`/api/games/${game.game_id}/analyze?home_id=${game.home_id}&visitor_id=${game.visitor_id}`)
                        .then(res => {
                            if (!res.ok) throw new Error("Fetch failed");
                            return res.json();
                        })
                        .then(data => {
                            gameCache[game.game_id] = data; // Replace promise with data
                            // Optional: Update UI to show "Ready"
                            const card = document.getElementById(`game-card-${game.game_id}`);
                            if (card) {
                                const indicator = document.createElement('div');
                                indicator.className = "absolute top-1 right-1 w-2 h-2 bg-green-500 rounded-full shadow";
                                indicator.title = "Analysis Ready";
                                card.appendChild(indicator);
                            }
                            return data;
                        })
                        .catch(err => {
                            console.warn(`Prefetch failed for ${game.game_id}`, err);
                            delete gameCache[game.game_id]; // Remove failed promise so we can retry
                        });

                    await gameCache[game.game_id]; // Wait for this specific request to finish before picking next
                } catch (e) {
                    // Ignore errors here, main loop continues
                }
            }
        }

        // Start workers
        const workers = [];
        for (let i = 0; i < concurrencyLimit; i++) {
            workers.push(worker());
        }
        await Promise.all(workers);
        console.log("Background prefetch complete.");
    }

    function renderDateTabs(dates) {
        const tabsContainer = document.getElementById('dateTabs');
        tabsContainer.innerHTML = '';

        dates.forEach(date => {
            const btn = document.createElement('button');
            const isActive = date === selectedDate;
            btn.className = `px-3 py-1.5 rounded text-xs font-bold transition-colors ${isActive ? 'bg-blue-500 text-white' : 'bg-gray-700 text-gray-400 hover:bg-gray-600'}`;
            btn.innerText = date;
            btn.onclick = () => {
                selectedDate = date;
                renderDateTabs(dates); // Re-render to update active state
                renderGames();
            };
            tabsContainer.appendChild(btn);
        });
    }

    function renderGames() {
        gamesList.innerHTML = '';
        const filteredGames = allGames.filter(g => g.date === selectedDate);

        if (filteredGames.length === 0) {
            gamesList.innerHTML = '<div class="text-gray-500 text-xs text-center py-4 w-full col-span-2">No active protocols for this cycle.</div>';
            return;
        }

        filteredGames.forEach(game => {
            const card = document.createElement('div');
            card.id = `game-card-${game.game_id}`; // ID for updates
            card.className = "bg-gray-800 p-4 rounded border border-gray-700 hover:border-blue-500 cursor-pointer transition-all relative overflow-hidden group";

            // Check cache status for immediate indicator
            let indicator = '';
            if (gameCache[game.game_id] && !(gameCache[game.game_id] instanceof Promise)) {
                indicator = '<div class="absolute top-1 right-1 w-2 h-2 bg-green-500 rounded-full shadow" title="Analysis Ready"></div>';
            }

            card.innerHTML = `
                ${indicator}
                <div class="flex justify-between items-center mt-2 relative z-10">
                    <div class="text-center w-1/3">
                         <img src="${game.visitor_logo}" class="w-10 h-10 mx-auto mb-1 object-contain" alt="${game.visitor}" onerror="this.style.display='none'">
                         <div class="text-white font-bold text-lg">${game.visitor}</div>
                    </div>
                    <span class="text-gray-500 text-xs font-mono">VS</span>
                     <div class="text-center w-1/3">
                         <img src="${game.home_logo}" class="w-10 h-10 mx-auto mb-1 object-contain" alt="${game.home}" onerror="this.style.display='none'">
                         <div class="text-white font-bold text-lg">${game.home}</div>
                    </div>
                </div>
                <div class="text-[10px] text-center text-gray-400 mt-2 font-mono bg-gray-900/50 py-1 rounded mb-2 flex justify-between px-2">
                    <span>${game.time}</span>
                    <span class="text-gray-600">Updated: ${game.last_updated || 'Now'}</span>
                </div>
                
                ${(() => {
                    if (!game.odds || Object.keys(game.odds).length === 0) return '';

                    const o = game.odds;
                    // Helper to parse "o215.5" -> 215.5 or "-110" -> -110
                    const getVal = (v) => {
                        if (!v || v === 'N/A') return null;
                        // Remove 'o', 'u' (case insensitive) for totals
                        const clean = v.toString().replace(/[ou]/gi, '');
                        const parsed = parseFloat(clean);
                        return isNaN(parsed) ? null : parsed;
                    };

                    // Spread Calc
                    const h_spr_o = getVal(o.spread_home_open);
                    const h_spr_c = getVal(o.spread_home_current);
                    // Visitor spread is inverse of home if distinct data not available
                    const v_spr_o = h_spr_o !== null ? -h_spr_o : null;
                    const v_spr_c = h_spr_c !== null ? -h_spr_c : null;

                    // Totals
                    const tot_o = getVal(o.total_open);
                    const tot_c = getVal(o.total_current);

                    // ML
                    const h_ml_o = getVal(o.ml_home_open);
                    const h_ml_c = getVal(o.ml_home_current);
                    const v_ml_o = getVal(o.ml_visitor_open);
                    const v_ml_c = getVal(o.ml_visitor_current);

                    // Thresholds
                    const SPREAD_THRESH = 1.0;
                    const TOTAL_THRESH = 1.5;
                    const ML_THRESH = 20;

                    const getDiffColor = (curr, open, thresh) => {
                        if (curr === null || open === null) return 'text-white';
                        const diff = Math.abs(curr - open);
                        return diff >= thresh ? 'text-yellow-400 font-bold' : 'text-white';
                    };

                    const fmtSpread = (v) => v === null ? '-' : (v > 0 ? '+' + v : v);

                    return `
                    <div class="mt-2 border-t border-gray-700 pt-2 text-[10px] font-mono">
                        <div class="grid grid-cols-2 gap-4 text-center">
                            <!-- Visitor Column -->
                            <div class="border-r border-gray-800 pr-2">
                                <div class="text-blue-400 font-bold mb-1 truncated">${game.visitor}</div>
                                <div class="flex justify-between items-center mb-1">
                                    <span class="text-gray-500">Spr:</span> 
                                    <span>
                                        <span class="text-gray-500 text-[9px]">${fmtSpread(v_spr_o)}</span> 
                                        <span class="text-gray-600 px-1">&rarr;</span> 
                                        <span class="${getDiffColor(v_spr_c, v_spr_o, SPREAD_THRESH)}">${fmtSpread(v_spr_c)}</span>
                                    </span>
                                </div>
                                <div class="flex justify-between items-center">
                                    <span class="text-gray-500">ML:</span> 
                                    <span>
                                        <span class="text-gray-500 text-[9px]">${v_ml_o || '-'}</span> 
                                        <span class="text-gray-600 px-1">&rarr;</span> 
                                        <span class="${getDiffColor(v_ml_c, v_ml_o, ML_THRESH)}">${v_ml_c || '-'}</span>
                                    </span>
                                </div>
                            </div>

                            <!-- Home Column -->
                            <div class="pl-2">
                                <div class="text-blue-400 font-bold mb-1 truncated">${game.home}</div>
                                <div class="flex justify-between items-center mb-1">
                                    <span class="text-gray-500">Spr:</span> 
                                    <span>
                                        <span class="text-gray-500 text-[9px]">${fmtSpread(h_spr_o)}</span> 
                                        <span class="text-gray-600 px-1">&rarr;</span> 
                                        <span class="${getDiffColor(h_spr_c, h_spr_o, SPREAD_THRESH)}">${fmtSpread(h_spr_c)}</span>
                                    </span>
                                </div>
                                <div class="flex justify-between items-center">
                                    <span class="text-gray-500">ML:</span> 
                                    <span>
                                        <span class="text-gray-500 text-[9px]">${h_ml_o || '-'}</span> 
                                        <span class="text-gray-600 px-1">&rarr;</span> 
                                        <span class="${getDiffColor(h_ml_c, h_ml_o, ML_THRESH)}">${h_ml_c || '-'}</span>
                                    </span>
                                </div>
                            </div>
                        </div>

                        <!-- Total Centered -->
                        <div class="text-center mt-2 pt-1 border-t border-gray-800">
                             <span class="text-gray-500 text-[9px] uppercase mr-2">Total</span>
                             <span class="text-gray-500 text-[9px]">${tot_o || '-'}</span>
                             <span class="text-gray-600 px-1">&rarr;</span>
                             <span class="${getDiffColor(tot_c, tot_o, TOTAL_THRESH)} text-sm">${tot_c || '-'}</span>
                        </div>
                    </div>
                    `;
                })()}
            `;
            card.onclick = () => runAnalysis(game);
            gamesList.appendChild(card);
        });
    }

    async function runAnalysis(game) {
        analysisArea.innerHTML = '';
        analysisArea.className = "hidden";
        loader.classList.remove('hidden');

        try {
            let report;

            // Check Cache
            if (gameCache[game.game_id]) {
                console.log(`Cache hit for ${game.game_id}`);
                // If it's a promise (still loading), await it
                if (gameCache[game.game_id] instanceof Promise) {
                    report = await gameCache[game.game_id];
                } else {
                    report = gameCache[game.game_id];
                }
            } else {
                console.log(`Cache miss for ${game.game_id}, fetching...`);
                // Standard fetch
                const res = await fetch(`/api/games/${game.game_id}/analyze?home_id=${game.home_id}&visitor_id=${game.visitor_id}`);
                if (!res.ok) {
                    const err = await res.json().catch(() => ({}));
                    throw new Error(err.detail || `Server Error: ${res.status}`);
                }
                report = await res.json();
                gameCache[game.game_id] = report; // Cache it
            }

            renderReport(report, game);
            loader.classList.add('hidden');
            analysisArea.classList.remove('hidden');
        } catch (e) {
            loader.classList.add('hidden');
            alert("Analysis Failed: " + e);
        }
    }

    function renderReport(report, game) {
        // Helper to render a team table
        const renderTable = (teamData, teamName, logoUrl) => {
            // Sort by Edge Strength
            const sortedPlayers = [...teamData.players].sort((a, b) => Math.abs(b.edge) - Math.abs(a.edge));

            let tableHtml = `
                <div class="mb-6">
                    <div class="flex items-center justify-between mb-3 border-b border-gray-700 pb-2">
                        <div class="flex items-center space-x-3">
                            <img src="${logoUrl}" class="w-6 h-6 object-contain" onerror="this.style.display='none'">
                            <h3 class="text-sm font-bold text-gray-300 uppercase tracking-wider">${teamName} Roster</h3>
                        </div>
                        <div class="text-xs font-mono text-blue-400 team-total-display">Total: ${teamData.total_projected.toFixed(1)}</div>
                    </div>
                    
                    <!-- Add Player Search Input -->
                    <div class="relative mb-2">
                        <input type="text" placeholder="+ Add Player to ${teamName}..." 
                            class="w-full bg-gray-900 border border-gray-800 rounded px-2 py-1 text-xs text-white focus:border-blue-500 focus:outline-none placeholder-gray-600"
                            onkeyup="if(event.key === 'Enter') window.auditor.searchPlayer(this.value, '${teamName}-results')"
                        >
                        <div id="${teamName}-results" class="hidden absolute top-full left-0 w-full bg-gray-800 border border-gray-700 z-50 rounded shadow-xl"></div>
                    </div>

                    <div class="w-full overflow-x-auto">
                        <table class="w-full text-left text-xs text-gray-400">
                            <thead class="text-[10px] uppercase bg-gray-900 text-gray-500 font-mono">
                                <tr>
                                    <th class="p-2">Player</th>
                                    <th class="p-2 text-center">Last</th>
                                    <th class="p-2 text-center">Mode</th>
                                    <th class="p-2 text-center">Med</th>
                                    <th class="p-2 text-center text-blue-400">Kernel</th>
                                    <th class="p-2 text-center">Line</th>
                                    <th class="p-2 text-right">Edge</th>
                                    <th class="p-2 text-center w-6">Slip</th>
                                    <th class="p-2 text-center w-6">Action</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-gray-700">
            `;

            sortedPlayers.forEach(p => {
                const edgeColor = p.edge > 0 ? "text-green-400" : "text-red-400";
                const bgClass = Math.abs(p.edge) >= 3.0 ? "bg-gray-800/50" : "";

                tableHtml += `
                    <tr class="${bgClass} hover:bg-gray-700 transition-colors" id="row-${p.id}">
                        <td class="p-2 font-bold text-gray-200 whitespace-nowrap">
                            ${p.name}
                            <div class="text-[9px] text-gray-600 font-mono">N=${p.sample}</div>
                            <!-- Backtrack Controls -->
                            <div class="flex space-x-1 mt-1 opacity-20 hover:opacity-100 transition-opacity">
                                <button onclick="window.auditor.runBacktrack(${p.id}, ${game.home_id === teamData.id ? game.visitor_id : game.home_id}, 1)" class="px-1 bg-gray-700 text-[8px] rounded hover:bg-blue-600 text-white" title="Run Audit for Last Game">-1</button>
                                <button onclick="window.auditor.runBacktrack(${p.id}, ${game.home_id === teamData.id ? game.visitor_id : game.home_id}, 2)" class="px-1 bg-gray-700 text-[8px] rounded hover:bg-blue-600 text-white" title="Run Audit for 2 Games Ago">-2</button>
                                <button onclick="window.auditor.runBacktrack(${p.id}, ${game.home_id === teamData.id ? game.visitor_id : game.home_id}, 3)" class="px-1 bg-gray-700 text-[8px] rounded hover:bg-blue-600 text-white" title="Run Audit for 3 Games Ago">-3</button>
                            </div>
                        </td>
                        <td class="p-2 text-center text-gray-500">${p.recent_points}</td>
                        <td class="p-2 text-center text-blue-300 font-mono">${p.stat_mode}</td>
                        <td class="p-2 text-center text-purple-300 font-mono">${p.stat_median}</td>
                        <td class="p-2 text-center font-bold text-white relative">
                            <span id="proj-${p.id}">${p.projection}</span>
                            <span id="actual-${p.id}" class="block text-[8px] text-gray-400 hidden"></span>
                        </td>
                        <td class="p-2 text-center">
                            <div class="font-bold text-gray-200">${p.market_line}</div>
                            <div class="text-[9px] uppercase tracking-wide ${p.is_estimated ? 'text-yellow-500' : 'text-green-400'}">
                                ${p.is_estimated ? 'ESTIMATE' : (p.bookmaker || 'LIVE')}
                            </div>
                        </td>
                        <td class="p-2 text-right font-bold font-mono ${edgeColor}">
                            ${p.edge > 0 ? "+" : ""}${p.edge}
                            <div class="w-16 h-1 bg-gray-700 rounded-full ml-auto mt-1 overflow-hidden">
                                <div class="${p.edge > 0 ? 'bg-green-500' : 'bg-red-500'} h-full" style="width: ${Math.min(Math.abs(p.edge) * 10, 100)}%"></div>
                            </div>
                        </td>

                         <td class="p-2 text-center">
                            <button onclick="window.auditor.addToCart(${p.id}, '${p.name.replace(/'/g, "\\'")}', ${p.market_line}, ${p.projection}, ${p.edge})" class="text-blue-500 hover:text-white bg-blue-500/10 hover:bg-blue-600 px-2 py-1 rounded text-xs font-bold transition-colors" title="Add to Slip">+</button>
                        </td>
                         <td class="p-2 text-center">
                            <button onclick="window.auditor.removePlayer(${p.id})" class="text-gray-600 hover:text-red-500 text-xs font-bold" title="Remove Player">X</button>
                        </td>
                    </tr>
                `;
            });

            tableHtml += `</tbody></table></div></div>`;
            return tableHtml;
        };

        let html = `
            <div class="text-center mb-6">
                <div class="text-xs text-gray-500 mb-1">WIN PROBABILITY OUTCOME</div>
                <h2 class="text-3xl font-black italic tracking-tighter text-white">
                    ${report.prediction.winner.toUpperCase()} <span class="text-blue-500 text-lg not-italic">by ${report.prediction.margin}</span>
                </h2>
                <div class="flex justify-center space-x-4 mt-2 text-xs font-mono text-gray-400">
                    <span>VIS: ${report.prediction.visitor_score}</span>
                    <span>HOME: ${report.prediction.home_score}</span>
                </div>
            </div>
            
            <div class="grid grid-cols-1 xl:grid-cols-2 gap-8">
                ${renderTable(report.visitor_team, game.visitor, game.visitor_logo)}
                ${renderTable(report.home_team, game.home, game.home_logo)}
            </div>
         `;

        analysisArea.innerHTML = html;
    }

    // Expose for onClick handlers
    window.auditor = {
        runBacktrack: async (playerId, opponentId, gamesBack) => {
            const row = document.getElementById(`row-${playerId}`);
            const projCell = document.getElementById(`proj-${playerId}`);
            const actualLabel = document.getElementById(`actual-${playerId}`);

            if (!row) return;

            // Visual loading state
            row.classList.add('animate-pulse');
            const originalProj = projCell.innerText;
            projCell.innerText = '...';

            try {
                // Determine opponent context (logic: if current opponent is X, that's just for the table. 
                // BUT for backtracking, the API handles fetching the *historical* opponent.
                // We just need to trigger the endpoint. 
                // Wait, the API requires 'opponent_id' for *upcoming* context if backtrack=0.
                // If backtrack > 0, the API ignores the passed opponent_id or uses it as fallback?
                // Let's check routes.py. 
                // Routes: if backtrack==0: use opponent_id. 
                // So for backtrack>0, we can pass 0 or anything.

                const res = await fetch(`/api/player/${playerId}/audit?opponent_id=${opponentId}&backtrack=${gamesBack}`);
                if (!res.ok) {
                    const errText = await res.text();
                    throw new Error(errText || res.statusText);
                }
                const data = await res.json();

                // Update UI
                projCell.innerText = data.projection;

                if (data.actual_score !== null && data.actual_score !== undefined) {
                    actualLabel.innerText = `ACTUAL: ${data.actual_score}`;
                    actualLabel.classList.remove('hidden');

                    // Highlight diff
                    const diff = data.actual_score - data.projection;
                    const diffColor = Math.abs(diff) < 3 ? 'text-green-400' : 'text-red-400';
                    actualLabel.className = `block text-[9px] font-mono mt-1 ${diffColor}`;
                } else {
                    actualLabel.innerText = "N/A";
                    actualLabel.classList.remove('hidden');
                }

            } catch (e) {
                console.error(e);
                alert("Backtrack failed: " + e);
                projCell.innerText = originalProj;
            } finally {
                row.classList.remove('animate-pulse');
            }
        },

        removePlayer: (playerId) => {
            const row = document.getElementById(`row-${playerId}`);
            if (!row) return;
            const projCell = document.getElementById(`proj-${playerId}`);
            const projVal = parseFloat(projCell.innerText);
            const tableBody = row.parentElement;
            const table = tableBody.parentElement;
            const container = table.parentElement.parentElement;
            const totalHeader = container.querySelector('.team-total-display');
            if (totalHeader) {
                let currentTotal = parseFloat(totalHeader.innerText.replace('Total: ', ''));
                if (!isNaN(currentTotal) && !isNaN(projVal)) {
                    let newTotal = currentTotal - projVal;
                    totalHeader.innerText = `Total: ${newTotal.toFixed(1)}`;
                }
            }
            row.remove();
        },

        searchPlayer: (query, resultsId) => { window.auditor.handleSearch(query, resultsId) },
        addPlayer: (playerId, teamName) => { window.auditor.handleAdd(playerId, teamName) },

        handleSearch: async (query, resultsId) => {
            const container = document.getElementById(resultsId);
            if (!query || query.length < 2) {
                container.classList.add('hidden');
                container.innerHTML = '';
                return;
            }

            try {
                const res = await fetch(`/api/players/search?query=${encodeURIComponent(query)}`);
                const players = await res.json();

                if (players.length === 0) {
                    container.innerHTML = '<div class="p-2 text-xs text-gray-500">No results</div>';
                } else {
                    container.innerHTML = players.map(p => `
                        <div class="p-2 hover:bg-gray-700 cursor-pointer text-xs text-gray-300 flex justify-between"
                             onclick="window.auditor.addPlayer('${p.id}', '${resultsId.replace('-results', '')}')">
                             <span>${p.name}</span>
                             <span class="text-gray-500 text-[10px]">${p.team}</span>
                        </div>
                    `).join('');
                }
                container.classList.remove('hidden');
            } catch (e) {
                console.error("Search failed", e);
            }
        },

        handleAdd: async (playerId, teamName) => {
            // 1. Clear search results
            const resultsId = `${teamName}-results`;
            document.getElementById(resultsId).classList.add('hidden');
            document.getElementById(resultsId).innerHTML = ''; // Clear items
            // Clear input
            document.getElementById(resultsId).previousElementSibling.value = '';

            // 2. Fetch data (Backtrack 0 for current projection)
            try {
                const res = await fetch(`/api/player/${playerId}/audit?opponent_id=0&backtrack=0`);
                if (!res.ok) throw new Error(await res.text());
                const p = await res.json();

                // 3. Render Row
                const container = document.getElementById(resultsId).parentElement.parentElement;
                const tbody = container.querySelector('tbody');

                const edgeColor = p.edge > 0 ? "text-green-400" : "text-red-400";
                const bgClass = Math.abs(p.edge) >= 3.0 ? "bg-gray-800/50" : "";

                const row = document.createElement('tr');
                row.className = `${bgClass} hover:bg-gray-700 transition-colors animate-pulse`;
                row.id = `row-${p.id}`;
                row.innerHTML = `
                        <td class="p-2 font-bold text-gray-200">
                            ${p.name}
                            <div class="text-[9px] text-gray-600 font-mono">N=${p.sample || 0}</div>
                             <div class="flex space-x-1 mt-1 opacity-20 hover:opacity-100 transition-opacity">
                                <button onclick="window.auditor.runBacktrack(${p.id}, 0, 1)" class="px-1 bg-gray-700 text-[8px] rounded hover:bg-blue-600 text-white">-1</button>
                                <button onclick="window.auditor.runBacktrack(${p.id}, 0, 2)" class="px-1 bg-gray-700 text-[8px] rounded hover:bg-blue-600 text-white">-2</button>
                                <button onclick="window.auditor.runBacktrack(${p.id}, 0, 3)" class="px-1 bg-gray-700 text-[8px] rounded hover:bg-blue-600 text-white">-3</button>
                            </div>
                        </td>
                        <td class="p-2 text-center text-gray-500">${p.recent_points || '-'}</td>
                        <td class="p-2 text-center text-blue-300 font-mono">${p.stat_mode || '-'}</td>
                        <td class="p-2 text-center text-purple-300 font-mono">${p.stat_median || '-'}</td>
                        <td class="p-2 text-center font-bold text-white relative">
                            <span id="proj-${p.id}">${p.projection}</span>
                            <span id="actual-${p.id}" class="block text-[8px] text-gray-400 hidden"></span>
                        </td>
                        <td class="p-2 text-center">${p.market_line || '-'}</td>
                        <td class="p-2 text-right font-bold font-mono ${edgeColor}">
                            ${p.edge > 0 ? "+" : ""}${p.edge}
                            <div class="w-16 h-1 bg-gray-700 rounded-full ml-auto mt-1 overflow-hidden">
                                <div class="${p.edge > 0 ? 'bg-green-500' : 'bg-red-500'} h-full" style="width: ${Math.min(Math.abs(p.edge) * 10, 100)}%"></div>
                            </div>
                        </td>
                         <td class="p-2 text-center">
                            <button onclick="window.auditor.addToCart(${p.id}, '${p.name.replace(/'/g, "\\'")}', ${p.market_line}, ${p.projection}, ${p.edge})" class="text-blue-500 hover:text-white bg-blue-500/10 hover:bg-blue-600 px-2 py-1 rounded text-xs font-bold transition-colors" title="Add to Slip">+</button>
                        </td>
                         <td class="p-2 text-center">
                            <button onclick="window.auditor.removePlayer(${p.id})" class="text-gray-600 hover:text-red-500 text-xs font-bold" title="Remove Player">X</button>
                        </td>
                 `;

                tbody.appendChild(row);

                // 4. Update Total
                const totalHeader = container.querySelector('.team-total-display');
                if (totalHeader) {
                    let currentTotal = parseFloat(totalHeader.innerText.replace('Total: ', ''));
                    let projVal = parseFloat(p.projection);
                    if (!isNaN(currentTotal) && !isNaN(projVal)) {
                        totalHeader.innerText = `Total: ${(currentTotal + projVal).toFixed(1)}`;
                    }
                }

                setTimeout(() => row.classList.remove('animate-pulse'), 1000);

            } catch (e) {
                alert("Failed to add player: " + e.message);
            }
        },

        // Cart Functions
        addToCart: (id, name, line, proj, edge) => {
            // Check if already in cart
            if (cart.some(item => item.id === id)) return;

            // Determine Over/Under based on edge
            // Edge > 0 means Projection > Line (OVER)
            // Edge < 0 means Projection < Line (UNDER)
            const type = edge >= 0 ? "OVER" : "UNDER";
            const typeColor = edge >= 0 ? "text-green-400" : "text-red-400";

            cart.push({
                id: id,
                name: name,
                line: line,
                proj: proj || "N/A",
                prop: 'PTS',
                type: type,
                typeColor: typeColor,
                odds: -110 // Default
            });
            window.auditor.renderCart();
        },

        removeFromCart: (index) => {
            cart.splice(index, 1);
            window.auditor.renderCart();
        },

        renderCart: () => {
            const list = document.getElementById('betSlipList');
            const count = document.getElementById('slipCount');
            const parlayDisplay = document.getElementById('parlayOdds');

            count.innerText = cart.length;

            if (cart.length === 0) {
                list.innerHTML = '<div class="text-center py-8 opacity-50">NO TARGETS ACQUIRED</div>';
                parlayDisplay.innerText = '--';
                return;
            }

            list.innerHTML = cart.map((item, idx) => `
                <div class="bg-gray-900 p-2 rounded border border-gray-700 flex justify-between items-center group">
                    <div>
                        <div class="font-bold text-blue-400">${item.name}</div>
                        <div class="text-[10px] text-gray-500"><span class="${item.typeColor} font-bold">${item.type}</span> ${item.line} ${item.prop}</div>
                         <div class="text-[9px] text-gray-600">Proj: ${item.proj}</div>
                    </div>
                    <button onclick="window.auditor.removeFromCart(${idx})" class="text-gray-600 hover:text-red-500 px-2">×</button>
                </div>
            `).join('');

            // Simple Parlay calc (approximate)
            // Decimal odds for -110 is ~1.91
            const decimal = Math.pow(1.91, cart.length);
            // Convert back to American
            let american = '';
            if (decimal >= 2.0) {
                american = '+' + Math.round((decimal - 1) * 100);
            } else {
                american = Math.round(-100 / (decimal - 1));
            }
            parlayDisplay.innerText = american;
        }
    };

    // Toggle Slip Logic
    window.toggleSlip = function () {
        const sidebar = document.getElementById('betSlipSidebar');
        const openBtn = document.getElementById('openSlipBtn');

        if (sidebar.classList.contains('hidden')) {
            sidebar.classList.remove('hidden'); // Show sidebar
            openBtn.classList.add('hidden');    // Hide button
        } else {
            sidebar.classList.add('hidden');    // Hide sidebar
            openBtn.classList.remove('hidden'); // Show button
        }
    };
});
