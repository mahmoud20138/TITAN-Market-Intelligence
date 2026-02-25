/**
 * TITAN MARKET INTELLIGENCE - App Initialization
 * Application startup and UI initialization.
 */

document.addEventListener('DOMContentLoaded', () => {
    // Update timestamp
    updateLastUpdate();

    // Initialize tooltips
    initTooltips();

    // Initialize mobile menu
    initMobileMenu();

    // Handle browser refresh
    window.addEventListener('beforeunload', () => {
        if (ws && ws.isConnected) {
            ws.disconnect();
        }
    });
});

/**
 * Update last update time
 */
function updateLastUpdate() {
    const now = new Date();
    const timeStr = now.toLocaleTimeString();

    const updateEl = document.getElementById('last-update');
    if (updateEl) {
        updateEl.textContent = `Updated: ${timeStr}`;
    }
}

/**
 * Initialize tooltips
 */
function initTooltips() {
    const tooltipTriggers = document.querySelectorAll('[data-tooltip]');
    const tooltipEl = document.getElementById('tooltip');

    tooltipTriggers.forEach(trigger => {
        trigger.addEventListener('mouseenter', (e) => {
            const tooltip = trigger.getAttribute('data-tooltip');
            if (tooltipEl) {
                tooltipEl.textContent = tooltip;
                tooltipEl.style.display = 'block';
                positionTooltip(e);
            }
        });

        trigger.addEventListener('mouseleave', () => {
            if (tooltipEl) {
                tooltipEl.style.display = 'none';
            }
        });
    });

    // Hide tooltip on mouse move
    document.addEventListener('mousemove', (e) => {
        const target = e.target.closest('[data-tooltip]');
        if (!target) {
            if (tooltipEl) {
                tooltipEl.style.display = 'none';
            }
        }
    });
}

/**
 * Position tooltip near the mouse
 */
function positionTooltip(event) {
    const tooltipEl = document.getElementById('tooltip');
    if (!tooltipEl) return;

    tooltipEl.style.display = 'block';
    tooltipEl.style.position = 'absolute';
    tooltipEl.style.zIndex = '9999';

    const tooltipWidth = tooltipEl.offsetWidth;
    const tooltipHeight = tooltipEl.offsetHeight;
    const viewportWidth = window.innerWidth;
    const viewportHeight = window.innerHeight;

    let x = event.pageX + 15;
    let y = event.pageY + 15;

    // Prevent overflow on right
    if (x + tooltipWidth > viewportWidth) {
        x = event.pageX - tooltipWidth - 15;
    }

    // Prevent overflow on bottom
    if (y + tooltipHeight > viewportHeight) {
        y = event.pageY - tooltipHeight - 15;
    }

    tooltipEl.style.left = `${x}px`;
    tooltipEl.style.top = `${y}px`;
}

/**
 * Initialize mobile navigation
 */
function initMobileMenu() {
    const navToggle = document.querySelector('.nav-toggle');
    const navLinks = document.querySelector('.nav-links');

    if (navToggle && navLinks) {
        navToggle.addEventListener('click', () => {
            navLinks.classList.toggle('show');
        });

        // Close menu when clicking outside
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.nav') && !e.target.closest('.nav-toggle')) {
                navLinks.classList.remove('show');
            }
        });
    }
}

/**
 * WebSocket message handlers
 */
if (typeof ws !== 'undefined') {
    // Handle new recommendations
    ws.on('new_recommendation', (data) => {
        addRecommendationCard(data);
        updateStats(data);
        showNotification(`New ${data.symbol} signal: ${data.recommendation}`);
    });

    // Handle recommendation updates
    ws.on('recommendation_update', (data) => {
        updateRecommendationCard(data);
        showNotification(`${data.symbol} recommendation updated`);
    });

    // Handle system status
    ws.on('system_status', (data) => {
        updateSystemStatus(data);
    });

    // Handle regime updates
    ws.on('regime_update', (data) => {
        updateRegimeBadge(data.regime);
        document.getElementById('regime-value').textContent = data.regime;
    });

    // Handle risk regime updates
    ws.on('risk_regime_update', (data) => {
        updateRiskRegimeBadge(data.regime);
        document.getElementById('risk-regime-value').textContent = data.regime;
    });

    // Handle session updates
    ws.on('session_update', (data) => {
        updateSessionIndicator(data);
    });

    // Handle opportunities updates
    ws.on('opportunities_update', (data) => {
        updateOpportunities(data.opportunities);
    });
}

/**
 * Add new recommendation card to the list
 */
function addRecommendationCard(rec) {
    const listEl = document.getElementById('recommendations-list');
    const emptyState = listEl.querySelector('.empty-state');

    if (emptyState) {
        emptyState.remove();
    }

    // Clone template and populate
    const template = document.getElementById('recommendation-card-template');
    const clone = template.cloneNode(true);

    // Update IDs and content
    const card = clone.querySelector('.signal-card');
    card.id = `rec-${rec.id}`;

    const symbol = card.querySelector('.symbol');
    symbol.textContent = rec.symbol;

    const verdict = card.querySelector('.verdict');
    verdict.className = `verdict verdict-${rec.recommendation.toLowerCase()}`;
    verdict.textContent = rec.recommendation;

    // Update stars
    const stars = card.querySelector('.stars');
    stars.innerHTML = '';
    for (let i = 0; i < 5; i++) {
        stars.innerHTML += i < rec.conviction_stars ? '★' : '☆';
    }

    const time = card.querySelector('.time');
    time.textContent = rec.lifecycle.valid_until.slice(0, 10);

    // Update confidence bar
    const confidenceFill = card.querySelector('.confidence-fill');
    confidenceFill.style.width = `${rec.confidence_pct}%`;
    const confidenceText = card.querySelector('.confidence-text');
    confidenceText.textContent = `${rec.confidence_pct}%`;

    // Update targets
    const targetsValue = card.querySelector('.detail-value');
    if (targetsValue) {
        targetsValue.innerHTML = rec.key_targets.map(t => `${t}`).join(' • ');
    }

    // Update invalidation
    const invalidation = card.querySelectorAll('.detail-value');
    if (invalidation[1]) {
        invalidation[1].textContent = rec.key_invalidation;
    }

    // Update time horizon
    const timeHorizon = card.querySelectorAll('.detail-value');
    if (timeHorizon[1]) {
        timeHorizon[1].textContent = rec.time_horizon;
    }

    // Add to list
    listEl.insertBefore(card, listEl.firstChild);
}

/**
 * Update recommendation card
 */
function updateRecommendationCard(rec) {
    const card = document.getElementById(`rec-${rec.id}`);
    if (!card) return;

    // Update status if changed
    const lifecycle = rec.lifecycle || {};
    if (lifecycle.status) {
        const statusClass = lifecycle.status.toLowerCase();
        card.classList.add(`status-${statusClass}`);
    }
}

/**
 * Update stats
 */
function updateStats(data) {
    if (data.active_recommendations !== undefined) {
        const activeRecs = document.getElementById('active-recs');
        activeRecs.textContent = data.active_recommendations;
    }

    if (data.today_signals !== undefined) {
        const todaySignals = document.getElementById('today-signals');
        todaySignals.textContent = data.today_signals;
    }

    if (data.hit_rate !== undefined) {
        const hitRate = document.getElementById('hit-rate');
        hitRate.textContent = `${data.hit_rate}%`;
    }

    if (data.avg_conviction !== undefined) {
        const avgConviction = document.getElementById('avg-conviction');
        avgConviction.textContent = `${(data.avg_conviction * 1).toFixed(1)}`;
    }
}

/**
 * Update system status indicator
 */
function updateSystemStatus(data) {
    const statusDot = document.querySelector('.status-dot');
    const statusText = document.querySelector('.status-text');

    // Remove all status classes
    statusDot.classList.remove('status-healthy', 'status-degraded', 'status-error');

    // Add appropriate status class
    if (data.overall === 'HEALTHY') {
        statusDot.classList.add('status-healthy');
    } else if (data.overall === 'DEGRADED') {
        statusDot.classList.add('status-degraded');
    } else {
        statusDot.classList.add('status-error');
    }

    statusText.textContent = `System ${data.overall || 'Unknown'}`;
}

/**
 * Update regime badge
 */
function updateRegimeBadge(regime) {
    const badge = document.getElementById('regime-badge');
    const regimeValue = document.getElementById('regime-value');

    const regimeColors = {
        'TRENDING_UP': 'var(--accent-green)',
        'TRENDING_DOWN': 'var(--accent-red)',
        'MEAN_REVERTING': 'var(--accent-blue)',
        'HIGH_VOLATILITY': 'var(--accent-yellow)',
        'COMPRESSION': 'var(--accent-purple)',
        'UNKNOWN': 'var(--text-muted)'
    };

    if (regimeColors[regime]) {
        badge.style.background = regimeColors[regime];
    }

    regimeValue.textContent = regime;
}

/**
 * Update risk regime badge
 */
function updateRiskRegimeBadge(regime) {
    const badge = document.getElementById('risk-regime-badge');
    const valueEl = document.getElementById('risk-regime-value');

    const regimeColors = {
        'RISK_ON': 'var(--accent-green)',
        'RISK_OFF': 'var(--accent-red)',
        'TRANSITIONAL': 'var(--accent-yellow)',
        'UNKNOWN': 'var(--text-muted)'
    };

    if (regimeColors[regime]) {
        badge.style.background = regimeColors[regime];
    }

    valueEl.textContent = regime;
}

/**
 * Update session indicator
 */
function updateSessionIndicator(data) {
    const indicator = document.getElementById('session-indicator');
    const dot = indicator.querySelector('.session-dot');
    const name = document.getElementById('session-name');

    indicator.classList.remove('on');

    const sessionColors = {
        'ASIAN': '#ff9800',
        'LONDON': '#00c853',
        'NY': '#2196f3',
        'OVERLAP': '#ffc107',
        'OFF_SESSION': '#78909c'
    };

    const sessionNames = {
        'ASIAN': 'Asian Session',
        'LONDON': 'London Session',
        'NY': 'New York Session',
        'OVERLAP': 'Session Overlap',
        'OFF_SESSION': 'Off Session'
    };

    dot.style.background = sessionColors[data.session] || '#78909c';
    name.textContent = sessionNames[data.session] || 'Off Session';
}

/**
 * Update opportunities list
 */
function updateOpportunities(opportunities) {
    const list = document.getElementById('opportunities-list');

    if (opportunities && opportunities.length > 0) {
        list.innerHTML = opportunities.map(opp => `
            <div class="opportunity-item">
                <div class="opportunity-symbol">${opp.symbol}</div>
                <div class="opportunity-direction verdict-${opp.direction.toLowerCase()}">${opp.direction}</div>
                <div class="opportunity-stars">
                    ${'★'.repeat(opp.conviction)}
                </div>
                <div class="opportunity-confidence">${opp.confidence}%</div>
            </div>
        `).join('');
    }
}

/**
 * Show notification
 */
function showNotification(message) {
    // Browser notification
    if ('Notification' in window && Notification.permission === 'granted') {
        new Notification('TITAN', {
            body: message,
            icon: '/static/icon-192.png'
        });
    }

    // In-app notification (could add toast notification)
    console.log('Notification:', message);
}

// Request notification permission on first interaction
if ('Notification' in window) {
    document.addEventListener('click', () => {
        if (Notification.permission === 'default') {
            Notification.requestPermission();
        }
    }, { once: true });
}
