/**
 * TITAN MARKET INTELLIGENCE - WebSocket Client
 * Handles real-time connection for live recommendations.
 */

class TitanWebSocket {
    constructor() {
        this.ws = null;
        this.reconnectDelay = 1000;
        this.maxReconnectDelay = 30000;
        this.handlers = new Map();
        this.isConnected = false;
        this.reconnectAttempts = 0;
    }

    connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/recommendations`;

        this.ws = new WebSocket(wsUrl);

        this.ws.onopen = () => this.onOpen();
        this.ws.onmessage = (event) => this.onMessage(event);
        this.ws.onclose = () => this.onClose();
        this.ws.onerror = (error) => this.onError(error);
    }

    onOpen() {
        console.log('TITAN WebSocket connected');
        this.isConnected = true;
        this.reconnectDelay = 1000;
        this.reconnectAttempts = 0;

        // Send initial subscription request
        if (this.ws.readyState === WebSocket.OPEN) {
            this.send({ type: 'subscribe', channels: ['recommendations', 'system_status'] });
        }
    }

    onMessage(event) {
        try {
            const msg = JSON.parse(event.data);

            // Route to registered handler
            const handler = this.handlers.get(msg.type);
            if (handler && typeof handler === 'function') {
                handler(msg.data);
            }
        } catch (e) {
            console.error('WebSocket message error:', e);
        }
    }

    onClose() {
        console.log('TITAN WebSocket disconnected');
        this.isConnected = false;

        // Attempt reconnection
        if (this.reconnectAttempts < 5) {
            this.reconnectAttempts++;
            setTimeout(() => this.connect(), this.reconnectDelay);
            this.reconnectDelay = Math.min(
                this.reconnectDelay * 2,
                this.maxReconnectDelay
            );
        }
    }

    onError(error) {
        console.error('TITAN WebSocket error:', error);
        this.isConnected = false;
    }

    on(messageType, callback) {
        this.handlers.set(messageType, callback);
    }

    off(messageType) {
        this.handlers.delete(messageType);
    }

    send(data) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(data));
        } else {
            console.warn('WebSocket not connected, message queued:', data);
        }
    }

    disconnect() {
        if (this.ws) {
            this.ws.close();
        }
        this.isConnected = false;
    }
}

// Global WebSocket instance
const ws = new TitanWebSocket();

// Auto-connect on page load
if (document.readyState === 'complete' || document.readyState === 'interactive') {
    ws.connect();
}

// Export for use in other files
if (typeof window !== 'undefined') {
    window.TitanWebSocket = TitanWebSocket;
}
