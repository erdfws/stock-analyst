import { useState, useEffect } from 'react';
import { api } from '../services/api';

function Dashboard() {
    const [watchlist, setWatchlist] = useState([]);
    const [portfolio, setPortfolio] = useState({ portfolio: [], summary: {} });
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    // 添加股票的表单
    const [newStockCode, setNewStockCode] = useState('');
    const [addType, setAddType] = useState('watchlist'); // 'watchlist' or 'portfolio'
    const [quantity, setQuantity] = useState(0);
    const [costPrice, setCostPrice] = useState(0);
    const [adding, setAdding] = useState(false);

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        setLoading(true);
        setError(null);
        try {
            const [watchlistRes, portfolioRes] = await Promise.all([
                api.getWatchlist(),
                api.getPortfolio()
            ]);
            setWatchlist(watchlistRes.watchlist || []);
            setPortfolio(portfolioRes);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const handleAddStock = async () => {
        if (!newStockCode.trim()) return;

        setAdding(true);
        try {
            if (addType === 'watchlist') {
                await api.addToWatchlist(newStockCode.trim());
            } else {
                await api.addToPortfolio(newStockCode.trim(), quantity, costPrice);
            }
            setNewStockCode('');
            setQuantity(0);
            setCostPrice(0);
            loadData();
        } catch (err) {
            setError(err.message);
        } finally {
            setAdding(false);
        }
    };

    const handleRemoveWatchlist = async (code) => {
        try {
            await api.removeFromWatchlist(code);
            loadData();
        } catch (err) {
            console.error(err);
        }
    };

    const handleRemovePortfolio = async (code) => {
        try {
            await api.removeFromPortfolio(code);
            loadData();
        } catch (err) {
            console.error(err);
        }
    };

    const formatNumber = (num) => {
        if (num === null || num === undefined) return '-';
        if (Math.abs(num) >= 100000000) {
            return (num / 100000000).toFixed(2) + '亿';
        }
        if (Math.abs(num) >= 10000) {
            return (num / 10000).toFixed(2) + '万';
        }
        return num.toFixed(2);
    };

    if (loading) {
        return (
            <div className="loading">
                <div className="loading-spinner"></div>
                <span style={{ marginLeft: '12px' }}>加载中...</span>
            </div>
        );
    }

    return (
        <div>
            <div className="page-header">
                <h1 className="page-title">📊 我的投资</h1>
            </div>

            {error && (
                <div className="message error">
                    ⚠️ {error}
                </div>
            )}

            {/* 添加股票 */}
            <div className="card" style={{ marginBottom: '24px' }}>
                <h3 className="section-title" style={{ marginBottom: '16px' }}>➕ 添加股票</h3>
                <div className="input-group">
                    <input
                        type="text"
                        className="input"
                        placeholder="输入股票代码，如 600519"
                        value={newStockCode}
                        onChange={(e) => setNewStockCode(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && handleAddStock()}
                    />
                    <select
                        className="select"
                        value={addType}
                        onChange={(e) => setAddType(e.target.value)}
                    >
                        <option value="watchlist">添加到自选</option>
                        <option value="portfolio">添加到持仓</option>
                    </select>
                    {addType === 'portfolio' && (
                        <>
                            <input
                                type="number"
                                className="input"
                                placeholder="数量"
                                value={quantity || ''}
                                onChange={(e) => setQuantity(parseInt(e.target.value) || 0)}
                                style={{ width: '100px' }}
                            />
                            <input
                                type="number"
                                className="input"
                                placeholder="成本价"
                                value={costPrice || ''}
                                onChange={(e) => setCostPrice(parseFloat(e.target.value) || 0)}
                                style={{ width: '120px' }}
                            />
                        </>
                    )}
                    <button
                        className="btn btn-primary"
                        onClick={handleAddStock}
                        disabled={adding || !newStockCode.trim()}
                    >
                        {adding ? '添加中...' : '添加'}
                    </button>
                </div>
            </div>

            {/* 持仓汇总 */}
            {portfolio.portfolio.length > 0 && (
                <div className="card" style={{ marginBottom: '24px', background: 'linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-tertiary) 100%)' }}>
                    <h3 className="section-title">💰 持仓汇总</h3>
                    <div className="grid grid-4" style={{ marginTop: '16px' }}>
                        <div className="stat-card">
                            <div className="stat-label">总成本</div>
                            <div className="stat-value">{formatNumber(portfolio.summary.total_cost)}</div>
                        </div>
                        <div className="stat-card">
                            <div className="stat-label">总市值</div>
                            <div className="stat-value">
                                {portfolio.summary.total_value ? formatNumber(portfolio.summary.total_value) : '加载中...'}
                            </div>
                        </div>
                        <div className="stat-card">
                            <div className="stat-label">总盈亏</div>
                            <div className="stat-value" style={{
                                color: portfolio.summary.total_pnl > 0 ? 'var(--success)' :
                                    portfolio.summary.total_pnl < 0 ? 'var(--danger)' : 'inherit'
                            }}>
                                {portfolio.summary.total_pnl !== null ? (
                                    <>
                                        {portfolio.summary.total_pnl > 0 ? '+' : ''}{formatNumber(portfolio.summary.total_pnl)}
                                    </>
                                ) : '-'}
                            </div>
                        </div>
                        <div className="stat-card">
                            <div className="stat-label">收益率</div>
                            <div className="stat-value" style={{
                                color: portfolio.summary.total_pnl_percent > 0 ? 'var(--success)' :
                                    portfolio.summary.total_pnl_percent < 0 ? 'var(--danger)' : 'inherit'
                            }}>
                                {portfolio.summary.total_pnl_percent !== null ? (
                                    <>
                                        {portfolio.summary.total_pnl_percent > 0 ? '+' : ''}
                                        {portfolio.summary.total_pnl_percent.toFixed(2)}%
                                    </>
                                ) : '-'}
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* 我的持仓 */}
            <div className="card" style={{ marginBottom: '24px' }}>
                <h3 className="section-title">📈 我的持仓 ({portfolio.portfolio.length})</h3>
                {portfolio.portfolio.length === 0 ? (
                    <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-tertiary)' }}>
                        暂无持仓，请添加您的持仓股票
                    </div>
                ) : (
                    <div className="stock-list">
                        {portfolio.portfolio.map((item) => (
                            <div key={item.stock_code} className="stock-row" style={{
                                display: 'flex',
                                justifyContent: 'space-between',
                                alignItems: 'center',
                                padding: '16px',
                                backgroundColor: 'var(--bg-tertiary)',
                                borderRadius: '8px',
                                marginTop: '12px'
                            }}>
                                <div style={{ flex: 1 }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                        <span style={{ fontWeight: '600', fontSize: '16px' }}>
                                            {item.quote?.name || item.stock_name || item.stock_code}
                                        </span>
                                        <span style={{ color: 'var(--text-tertiary)', fontSize: '12px' }}>
                                            {item.stock_code}
                                        </span>
                                    </div>
                                    <div style={{ fontSize: '12px', color: 'var(--text-secondary)', marginTop: '4px' }}>
                                        持仓: {item.quantity}股 · 成本: ¥{item.cost_price.toFixed(2)}
                                    </div>
                                </div>
                                <div style={{ textAlign: 'right', marginRight: '16px' }}>
                                    {item.quote ? (
                                        <>
                                            <div style={{
                                                fontSize: '18px',
                                                fontWeight: '600',
                                                color: item.quote.change >= 0 ? 'var(--success)' : 'var(--danger)'
                                            }}>
                                                ¥{item.quote.price?.toFixed(2) || '-'}
                                            </div>
                                            <div style={{
                                                fontSize: '12px',
                                                color: item.quote.change >= 0 ? 'var(--success)' : 'var(--danger)'
                                            }}>
                                                {item.quote.change >= 0 ? '▲' : '▼'} {Math.abs(item.quote.change_percent || 0).toFixed(2)}%
                                            </div>
                                        </>
                                    ) : (
                                        <div style={{ color: 'var(--text-tertiary)' }}>加载中...</div>
                                    )}
                                </div>
                                <div style={{ textAlign: 'right', minWidth: '100px' }}>
                                    {item.pnl !== null ? (
                                        <>
                                            <div style={{
                                                fontSize: '14px',
                                                fontWeight: '600',
                                                color: item.pnl >= 0 ? 'var(--success)' : 'var(--danger)'
                                            }}>
                                                {item.pnl >= 0 ? '+' : ''}{formatNumber(item.pnl)}
                                            </div>
                                            <div style={{
                                                fontSize: '12px',
                                                color: item.pnl_percent >= 0 ? 'var(--success)' : 'var(--danger)'
                                            }}>
                                                {item.pnl_percent >= 0 ? '+' : ''}{item.pnl_percent?.toFixed(2)}%
                                            </div>
                                        </>
                                    ) : (
                                        <div style={{ color: 'var(--text-tertiary)' }}>-</div>
                                    )}
                                </div>
                                <button
                                    className="btn btn-secondary"
                                    style={{ padding: '6px 12px', marginLeft: '12px' }}
                                    onClick={() => handleRemovePortfolio(item.stock_code)}
                                >
                                    🗑️
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* 自选股 */}
            <div className="card">
                <h3 className="section-title">⭐ 自选股 ({watchlist.length})</h3>
                {watchlist.length === 0 ? (
                    <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-tertiary)' }}>
                        暂无自选股，请添加您关注的股票
                    </div>
                ) : (
                    <div className="stock-list">
                        {watchlist.map((item) => (
                            <div key={item.stock_code} className="stock-row" style={{
                                display: 'flex',
                                justifyContent: 'space-between',
                                alignItems: 'center',
                                padding: '12px 16px',
                                backgroundColor: 'var(--bg-tertiary)',
                                borderRadius: '8px',
                                marginTop: '8px'
                            }}>
                                <div style={{ flex: 1 }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                        <span style={{ fontWeight: '600' }}>
                                            {item.quote?.name || item.stock_name || item.stock_code}
                                        </span>
                                        <span style={{ color: 'var(--text-tertiary)', fontSize: '12px' }}>
                                            {item.stock_code}
                                        </span>
                                    </div>
                                </div>
                                <div style={{ textAlign: 'right', marginRight: '16px' }}>
                                    {item.quote ? (
                                        <>
                                            <div style={{
                                                fontSize: '16px',
                                                fontWeight: '600',
                                                color: item.quote.change >= 0 ? 'var(--success)' : 'var(--danger)'
                                            }}>
                                                ¥{item.quote.price?.toFixed(2) || '-'}
                                            </div>
                                            <div style={{
                                                fontSize: '12px',
                                                color: item.quote.change >= 0 ? 'var(--success)' : 'var(--danger)'
                                            }}>
                                                {item.quote.change >= 0 ? '▲' : '▼'} {Math.abs(item.quote.change_percent || 0).toFixed(2)}%
                                            </div>
                                        </>
                                    ) : (
                                        <div style={{ color: 'var(--text-tertiary)' }}>加载中...</div>
                                    )}
                                </div>
                                <button
                                    className="btn btn-secondary"
                                    style={{ padding: '6px 12px' }}
                                    onClick={() => handleRemoveWatchlist(item.stock_code)}
                                >
                                    🗑️
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* 刷新按钮 */}
            <div style={{ textAlign: 'center', marginTop: '24px' }}>
                <button className="btn btn-secondary" onClick={loadData}>
                    🔄 刷新数据
                </button>
            </div>
        </div>
    );
}

export default Dashboard;
