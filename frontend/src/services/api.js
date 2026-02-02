const API_BASE = '/api';

export const api = {
    // Market endpoints
    async getMarketOverview() {
        const res = await fetch(`${API_BASE}/market/overview`);
        if (!res.ok) throw new Error('Failed to fetch market overview');
        return res.json();
    },

    async getMarketAnalysis() {
        const res = await fetch(`${API_BASE}/market/analysis`);
        if (!res.ok) throw new Error('Failed to fetch market analysis');
        return res.json();
    },

    // Stock endpoints
    async getStockQuote(code) {
        const res = await fetch(`${API_BASE}/stock/${code}/quote`);
        if (!res.ok) throw new Error(`Stock ${code} not found`);
        return res.json();
    },

    async getStockIndicators(code) {
        const res = await fetch(`${API_BASE}/stock/${code}/indicators`);
        if (!res.ok) throw new Error('Failed to fetch indicators');
        return res.json();
    },

    async getStockMoneyFlow(code) {
        const res = await fetch(`${API_BASE}/stock/${code}/moneyflow`);
        if (!res.ok) throw new Error('Failed to fetch money flow');
        return res.json();
    },

    async analyzeStock(code) {
        const res = await fetch(`${API_BASE}/stock/${code}/analyze`, {
            method: 'POST'
        });
        if (!res.ok) throw new Error('Failed to analyze stock');
        return res.json();
    },

    async deepAnalyzeStock(code) {
        const res = await fetch(`${API_BASE}/stock/${code}/deep-analysis`);
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || 'Failed to perform deep analysis');
        }
        return res.json();
    },


    // Settings endpoints
    async getSettings() {
        const res = await fetch(`${API_BASE}/settings`);
        if (!res.ok) throw new Error('Failed to fetch settings');
        return res.json();
    },

    async updateSettings(settings) {
        const res = await fetch(`${API_BASE}/settings`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(settings)
        });
        if (!res.ok) throw new Error('Failed to update settings');
        return res.json();
    },

    async validateApiKey(apiKey) {
        const res = await fetch(`${API_BASE}/settings/validate-key`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ api_key: apiKey })
        });
        if (!res.ok) throw new Error('Failed to validate API key');
        return res.json();
    },

    async getAvailableModels() {
        const res = await fetch(`${API_BASE}/settings/models`);
        if (!res.ok) throw new Error('Failed to fetch models');
        return res.json();
    },

    // History endpoints
    async getAnalysisHistory(limit = 20) {
        const res = await fetch(`${API_BASE}/stock/history/list?limit=${limit}`);
        if (!res.ok) throw new Error('Failed to fetch history');
        return res.json();
    },

    async deleteHistory(historyId) {
        const res = await fetch(`${API_BASE}/stock/history/${historyId}`, {
            method: 'DELETE'
        });
        if (!res.ok) throw new Error('Failed to delete history');
        return res.json();
    },

    async clearAllHistory() {
        const res = await fetch(`${API_BASE}/stock/history/clear/all`, {
            method: 'DELETE'
        });
        if (!res.ok) throw new Error('Failed to clear history');
        return res.json();
    },

    async getHistoryDetail(historyId) {
        const res = await fetch(`${API_BASE}/stock/history/${historyId}`);
        if (!res.ok) throw new Error('Failed to fetch history detail');
        return res.json();
    },

    // Watchlist endpoints
    async getWatchlist() {
        const res = await fetch(`${API_BASE}/watchlist`);
        if (!res.ok) throw new Error('Failed to fetch watchlist');
        return res.json();
    },

    async addToWatchlist(stockCode, notes = '') {
        const res = await fetch(`${API_BASE}/watchlist`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ stock_code: stockCode, notes })
        });
        if (!res.ok) throw new Error('Failed to add to watchlist');
        return res.json();
    },

    async removeFromWatchlist(stockCode) {
        const res = await fetch(`${API_BASE}/watchlist/${stockCode}`, {
            method: 'DELETE'
        });
        if (!res.ok) throw new Error('Failed to remove from watchlist');
        return res.json();
    },

    // Portfolio endpoints
    async getPortfolio() {
        const res = await fetch(`${API_BASE}/portfolio`);
        if (!res.ok) throw new Error('Failed to fetch portfolio');
        return res.json();
    },

    async addToPortfolio(stockCode, quantity = 0, costPrice = 0, notes = '') {
        const res = await fetch(`${API_BASE}/portfolio`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                stock_code: stockCode,
                quantity,
                cost_price: costPrice,
                notes
            })
        });
        if (!res.ok) throw new Error('Failed to add to portfolio');
        return res.json();
    },

    async updatePortfolio(stockCode, quantity, costPrice, notes) {
        const res = await fetch(`${API_BASE}/portfolio/${stockCode}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ quantity, cost_price: costPrice, notes })
        });
        if (!res.ok) throw new Error('Failed to update portfolio');
        return res.json();
    },

    async removeFromPortfolio(stockCode) {
        const res = await fetch(`${API_BASE}/portfolio/${stockCode}`, {
            method: 'DELETE'
        });
        if (!res.ok) throw new Error('Failed to remove from portfolio');
        return res.json();
    }
};
