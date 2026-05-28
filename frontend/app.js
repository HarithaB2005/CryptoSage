/**
 * CryptoSage v2.0 — Frontend Application
 * ========================================
 * Fix 5: Live ADK Activity Feed — real-time agent status display
 * + Proactive Whale Alert toast notifications
 * + Ticker bar auto-refresh
 */

// ── WebSocket State ──────────────────────────────────────────────────────────
let ws = null;
let sessionId = null;
let isProcessing = false;
const MAX_LOG_ENTRIES = 8;

// ── DOM References ───────────────────────────────────────────────────────────
const chatMessages  = document.getElementById('chatMessages');
const chatInput     = document.getElementById('chatInput');
const sendButton    = document.getElementById('sendButton');
const typingIndicator = document.getElementById('typingIndicator');
const typingAgent   = document.getElementById('typingAgent');
const statusDot     = document.getElementById('statusDot');
const statusText    = document.getElementById('statusText');
const agentLog      = document.getElementById('agentLog');
const whaleAlerts   = document.getElementById('whaleAlerts');

// ── WebSocket Connection ──────────────────────────────────────────────────────
function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;
    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
        setConnectionStatus('connected', '6 Agents Online');
    };

    ws.onclose = () => {
        setConnectionStatus('disconnected', 'Reconnecting...');
        setTimeout(connectWebSocket, 3000);
    };

    ws.onerror = () => {
        setConnectionStatus('disconnected', 'Connection Error');
    };

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        handleServerMessage(data);
    };
}

function handleServerMessage(data) {
    switch (data.type) {
        case 'connected':
            sessionId = data.session_id;
            break;

        case 'agent_start':
        case 'agent_active':
            // Fix 5: Update the live activity feed
            updateAgentCard(data.agent, 'active', data.action || 'Running...');
            addLogEntry(data.display_name || data.agent, data.action || 'Active', 'active');
            updateTypingIndicator(data.display_name || data.agent);
            break;

        case 'agents_idle':
            // All agents done — reset all to idle
            (data.agents_used || []).forEach(a => updateAgentCard(a, 'done'));
            setTimeout(() => {
                document.querySelectorAll('.agent-indicator').forEach(el => {
                    el.className = 'agent-indicator idle';
                });
                document.querySelectorAll('.agent-status-text').forEach(el => {
                    el.textContent = 'Idle';
                });
            }, 2000);
            break;

        case 'response':
            hideTypingIndicator();
            addAgentMessage(data.message, data.display_name || data.agent, data.agents_used || []);
            isProcessing = false;
            sendButton.disabled = false;
            chatInput.disabled = false;
            chatInput.focus();
            break;

        case 'whale_alert_push':
            // Proactive whale notification — user didn't ask for this!
            showWhaleToast(data.alert);
            addWhaleAlertCard(data.alert);
            break;

        case 'error':
            hideTypingIndicator();
            addErrorMessage(data.message);
            isProcessing = false;
            sendButton.disabled = false;
            chatInput.disabled = false;
            break;
    }
}

// ── Fix 5: ADK Activity Feed ─────────────────────────────────────────────────
function addLogEntry(agentName, action, state = 'active') {
    // Remove placeholder
    const placeholder = agentLog.querySelector('.log-placeholder');
    if (placeholder) placeholder.remove();

    const now = new Date().toLocaleTimeString('en', { hour12: false,
        hour: '2-digit', minute: '2-digit', second: '2-digit' });
    const entry = document.createElement('div');
    entry.className = `log-entry ${state}`;
    entry.innerHTML = `
        <span class="log-time">${now}</span>
        <span class="log-agent">${agentName}</span>
        <span class="log-action">→ ${action}</span>
    `;
    agentLog.appendChild(entry);
    agentLog.scrollTop = agentLog.scrollHeight;

    // Keep log clean
    const entries = agentLog.querySelectorAll('.log-entry');
    if (entries.length > MAX_LOG_ENTRIES) {
        entries[0].remove();
    }
}

function updateAgentCard(agentId, state, statusMsg) {
    // Map agent IDs to card element IDs
    const cardMap = {
        'cryptosage_orchestrator': 'agent-orchestrator',
        'market_analyst':          'agent-market',
        'sentiment_analyst':       'agent-sentiment',
        'risk_analyst':            'agent-risk',
        'report_generator':        'agent-report',
        'whale_alert_monitor':     'agent-whale',
    };
    const cardId = cardMap[agentId];
    if (!cardId) return;

    const card = document.getElementById(cardId);
    if (!card) return;

    const indicator = card.querySelector('.agent-indicator');
    const statusEl  = card.querySelector('.agent-status-text');

    indicator.className = `agent-indicator ${state}`;
    if (statusMsg) statusEl.textContent = statusMsg.length > 18
        ? statusMsg.substring(0, 18) + '...' : statusMsg;
    else if (state === 'done') statusEl.textContent = '✓ Done';
    else if (state === 'idle') statusEl.textContent = 'Idle';
}

function updateTypingIndicator(agentName) {
    typingIndicator.style.display = 'flex';
    typingAgent.textContent = agentName;
}

function hideTypingIndicator() {
    typingIndicator.style.display = 'none';
}

// ── Whale Alert UI ────────────────────────────────────────────────────────────
function showWhaleToast(alert) {
    // Remove existing toast if any
    const existing = document.querySelector('.whale-toast');
    if (existing) existing.remove();

    const severity = alert.severity || 'MEDIUM';
    const signal   = (alert.signal || 'NEUTRAL').toLowerCase();
    const toast = document.createElement('div');
    toast.className = 'whale-toast';
    toast.innerHTML = `
        <div class="whale-toast-header">
            <span>🐋</span>
            <span>Whale Alert — ${severity}</span>
        </div>
        <div class="whale-toast-body">${alert.alert_message || 'Large on-chain transaction detected'}</div>
        <div class="whale-toast-dismiss">Click to dismiss • auto-closes in 12s</div>
    `;
    toast.onclick = () => toast.remove();
    document.body.appendChild(toast);
    setTimeout(() => {
        if (toast.parentNode) {
            toast.style.animation = 'toastOut 0.4s ease forwards';
            setTimeout(() => toast.remove(), 400);
        }
    }, 12000);
}

function addWhaleAlertCard(alert) {
    // Remove placeholder
    const placeholder = whaleAlerts.querySelector('.whale-placeholder');
    if (placeholder) placeholder.remove();

    const severity = (alert.severity || 'MEDIUM').toLowerCase().replace(/[^a-z]/g, '');
    const signal   = (alert.signal || 'NEUTRAL').toLowerCase();
    const vol      = alert.total_volume_usd
        ? `$${(alert.total_volume_usd / 1_000_000).toFixed(1)}M` : '';

    const card = document.createElement('div');
    card.className = `whale-alert-card ${severity}`;
    card.innerHTML = `
        <div class="whale-alert-header">
            <span class="whale-alert-severity">${alert.severity || '🟡 MEDIUM'}</span>
            <span class="whale-alert-coin">${(alert.coin || 'BTC').toUpperCase()} ${vol}</span>
        </div>
        <div class="whale-alert-message">${alert.alert_message || 'Large transaction detected'}</div>
        <span class="whale-alert-signal ${signal}">${alert.signal || 'NEUTRAL'}</span>
    `;
    whaleAlerts.insertBefore(card, whaleAlerts.firstChild);

    // Keep max 3 cards
    const cards = whaleAlerts.querySelectorAll('.whale-alert-card');
    if (cards.length > 3) cards[cards.length - 1].remove();
}

// ── Chat UI ───────────────────────────────────────────────────────────────────
function addUserMessage(text) {
    const div = document.createElement('div');
    div.className = 'message user-message fade-in';
    div.innerHTML = `<div class="message-content"><p>${escapeHtml(text)}</p></div>`;
    chatMessages.appendChild(div);
    scrollToBottom();
}

function addAgentMessage(text, agentName, agentsUsed) {
    const div = document.createElement('div');
    div.className = 'message agent-message fade-in';
    const agentClass = getAgentClass(agentName);
    const badgeLabel = agentsUsed && agentsUsed.length > 1
        ? `${agentName} (+${agentsUsed.length - 1} agents)`
        : agentName;

    div.innerHTML = `
        <div class="message-content">
            <div class="agent-badge ${agentClass}">${badgeLabel}</div>
            <div class="message-body">${formatMarkdown(text)}</div>
        </div>
    `;
    chatMessages.appendChild(div);
    scrollToBottom();
}

function addErrorMessage(text) {
    const div = document.createElement('div');
    div.className = 'message error-message fade-in';
    div.innerHTML = `
        <div class="message-content">
            <div class="agent-badge error">⚠️ Error</div>
            <p>${escapeHtml(text)}</p>
            <p class="hint">Make sure GOOGLE_API_KEY is set in your .env file.</p>
        </div>
    `;
    chatMessages.appendChild(div);
    scrollToBottom();
}

function sendMessage() {
    const text = chatInput.value.trim();
    if (!text || isProcessing || !ws || ws.readyState !== WebSocket.OPEN) return;

    isProcessing = true;
    sendButton.disabled = true;
    chatInput.disabled = true;

    // Reset agent log for new query
    agentLog.innerHTML = '<div class="log-placeholder">Starting...</div>';
    document.querySelectorAll('.agent-indicator').forEach(el => {
        el.className = 'agent-indicator idle';
    });
    document.querySelectorAll('.agent-status-text').forEach(el => {
        el.textContent = 'Idle';
    });

    addUserMessage(text);
    chatInput.value = '';

    ws.send(JSON.stringify({ type: 'query', message: text, session_id: sessionId }));
    updateTypingIndicator('🧠 Orchestrator');
}

// ── Ticker Bar ───────────────────────────────────────────────────────────────
async function updateTicker() {
    const coins = ['bitcoin', 'ethereum', 'solana', 'binancecoin', 'ripple'];
    const symbols = ['btc', 'eth', 'sol', 'bnb', 'xrp'];

    try {
        const url = `https://api.coingecko.com/api/v3/simple/price?ids=${coins.join(',')}&vs_currencies=usd&include_24hr_change=true`;
        const res  = await fetch(url);
        const data = await res.json();

        coins.forEach((coin, i) => {
            const sym  = symbols[i];
            const info = data[coin];
            if (!info) return;

            const priceEl  = document.querySelector(`#ticker-${sym} .ticker-price`);
            const changeEl = document.querySelector(`#ticker-${sym} .ticker-change`);
            if (!priceEl) return;

            const price  = info.usd;
            const change = info.usd_24h_change?.toFixed(2);

            priceEl.textContent = price >= 1000
                ? `$${price.toLocaleString('en', { maximumFractionDigits: 0 })}`
                : `$${price.toFixed(4)}`;

            if (change !== undefined) {
                const isPos = parseFloat(change) >= 0;
                changeEl.textContent = `${isPos ? '+' : ''}${change}%`;
                changeEl.className = `ticker-change ${isPos ? 'positive' : 'negative'}`;
            }
        });
    } catch(e) {
        // Fail silently — ticker is non-critical
    }
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function setConnectionStatus(state, text) {
    statusDot.className = `status-dot ${state}`;
    statusText.textContent = text;
}

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function escapeHtml(text) {
    return text.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

function formatMarkdown(text) {
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
        .replace(/^#{1,3}\s+(.*)/gm, '<h4>$1</h4>')
        .replace(/^[-•]\s+(.*)/gm, '<li>$1</li>')
        .replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>')
        .replace(/\n{2,}/g, '</p><p>')
        .replace(/\n/g, '<br>');
}

function getAgentClass(agentName) {
    if (!agentName) return 'orchestrator';
    const n = agentName.toLowerCase();
    if (n.includes('market'))    return 'market';
    if (n.includes('sentiment')) return 'sentiment';
    if (n.includes('risk'))      return 'risk';
    if (n.includes('report'))    return 'report';
    if (n.includes('whale'))     return 'whale';
    return 'orchestrator';
}

// ── Event Listeners ───────────────────────────────────────────────────────────
sendButton.addEventListener('click', sendMessage);
chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
});

// Quick action buttons
document.querySelectorAll('.action-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const query = btn.getAttribute('data-query');
        if (query) {
            chatInput.value = query;
            sendMessage();
        }
    });
});

// ── Init ──────────────────────────────────────────────────────────────────────
connectWebSocket();
updateTicker();
setInterval(updateTicker, 30000);  // Refresh ticker every 30s
