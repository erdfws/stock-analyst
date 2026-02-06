import { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { api } from '../services/api';

function Analysis() {
    const navigate = useNavigate();
    const { code: urlCode } = useParams();
    const [stockCode, setStockCode] = useState('');
    const [market, setMarket] = useState('A');
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [history, setHistory] = useState([]);
    const [showHistory, setShowHistory] = useState(true);


    // 加载历史记录
    const loadHistory = async () => {
        try {
            const data = await api.getAnalysisHistory(10);
            setHistory(data.history || []);
        } catch (err) {
            console.error('Failed to load history:', err);
        }
    };

    useEffect(() => {
        loadHistory();
    }, []);

    const handleAnalyze = async () => {
        if (!stockCode.trim()) {
            setError('请输入股票代码');
            return;
        }

        setLoading(true);
        setError(null);
        setResult(null);

        try {
            const data = await api.analyzeStock(stockCode.trim());
            setResult(data);
            // 刷新历史记录
            loadHistory();
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const handleDeleteHistory = async (id) => {
        try {
            await api.deleteHistory(id);
            loadHistory();
        } catch (err) {
            console.error('Failed to delete:', err);
        }
    };

    const handleClearAll = async () => {
        if (confirm('确定要清空所有历史记录吗？')) {
            try {
                await api.clearAllHistory();
                loadHistory();
            } catch (err) {
                console.error('Failed to clear:', err);
            }
        }
    };

    const handleHistoryClick = async (historyId) => {
        setLoading(true);
        setError(null);
        try {
            const detail = await api.getHistoryDetail(historyId);
            if (detail && detail.analysis_data) {
                // 检查是否是新格式（包含完整数据）还是旧格式（只有pillars和verdict）
                const data = detail.analysis_data;
                if (data.quote && data.indicators && data.money_flow) {
                    // 新格式：完整的分析结果
                    setResult(data);
                    setStockCode(data.quote.code);
                } else if (data.pillars && data.verdict) {
                    // 旧格式：只有pillars和verdict，构建部分结果
                    setResult({
                        quote: {
                            code: detail.stock_code,
                            name: detail.stock_name,
                            price: 0,
                            change: 0,
                            change_percent: 0,
                            market: detail.market
                        },
                        indicators: {
                            ma5: 'N/A', ma10: 'N/A', ma20: 'N/A',
                            rsi: 0, macd: 0, macd_signal: 0,
                            kdj_k: 0, kdj_d: 0, kdj_j: 0
                        },
                        money_flow: {
                            main_net_inflow_today: 0,
                            main_net_inflow_5d: 0,
                            trend: '历史数据'
                        },
                        pillars: data.pillars,
                        verdict: data.verdict
                    });
                    setStockCode(detail.stock_code);
                    setError('⚠️ 这是旧版历史记录，仅显示分析结论。如需完整数据请重新分析。');
                } else {
                    setError('历史记录数据格式异常');
                }
            } else {
                setError('无法加载历史记录详情');
            }
        } catch (err) {
            console.error('Failed to load history detail:', err);
            setError('加载历史记录失败');
        } finally {
            setLoading(false);
        }
    };

    const formatNumber = (num) => {
        if (num === null || num === undefined) return 'N/A';
        if (Math.abs(num) >= 100000000) {
            return (num / 100000000).toFixed(2) + '亿';
        }
        if (Math.abs(num) >= 10000) {
            return (num / 10000).toFixed(2) + '万';
        }
        return num.toFixed(2);
    };

    const getRatingClass = (rating) => {
        if (!rating) return 'hold';
        const r = rating.toLowerCase();
        if (r.includes('buy')) return 'buy';
        if (r.includes('sell')) return 'sell';
        return 'hold';
    };

    const getRatingColor = (rating) => {
        if (!rating) return 'var(--text-tertiary)';
        const r = rating.toLowerCase();
        if (r.includes('strong buy')) return 'var(--success)';
        if (r.includes('buy')) return '#4ade80';
        if (r.includes('strong sell')) return 'var(--danger)';
        if (r.includes('sell')) return '#f87171';
        return 'var(--warning)';
    };

    const formatDate = (dateStr) => {
        const d = new Date(dateStr);
        return d.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
    };

    const pillarIcons = {
        accounting: '🏛️',
        market: '🌍',
        investment: '♟️',
        regulatory: '⚖️',
        ecosystem: '🕸️'
    };

    const pillarNames = {
        accounting: 'Accounting 财务分析',
        market: 'Market 市场分析',
        investment: 'Investment 投资分析',
        regulatory: 'Regulatory 监管分析',
        ecosystem: 'Ecosystem 生态分析'
    };

    return (
        <div>
            <div className="page-header">
                <h1 className="page-title">💡 智能买卖建议</h1>
            </div>

            {/* Search Bar */}
            <div className="card" style={{ marginBottom: '24px' }}>
                <div className="input-group">
                    <input
                        type="text"
                        className="input"
                        placeholder="输入股票代码，如 600519、00700、AAPL"
                        value={stockCode}
                        onChange={(e) => setStockCode(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && handleAnalyze()}
                    />
                    <select
                        className="select"
                        value={market}
                        onChange={(e) => setMarket(e.target.value)}
                    >
                        <option value="A">A股</option>
                        <option value="HK">港股</option>
                        <option value="US">美股</option>
                    </select>
                    <button
                        className="btn btn-primary"
                        onClick={handleAnalyze}
                        disabled={loading}
                    >
                        {loading ? '分析中...' : '🔍 分析'}
                    </button>
                    <button
                        className="btn"
                        onClick={() => {
                            if (stockCode) {
                                navigate(`/deep-analysis/${stockCode}`);
                            } else {
                                alert('请先输入股票代码');
                            }
                        }}
                        disabled={loading || !stockCode}
                        style={{
                            background: 'var(--accent)',
                            color: 'white',
                            border: 'none'
                        }}
                    >
                        🔬 深度分析
                    </button>
                </div>
            </div>

            {/* History Section */}
            {history.length > 0 && (
                <div className="card" style={{ marginBottom: '24px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                        <h3 className="section-title" style={{ margin: 0 }}>
                            📜 分析历史
                            <span style={{ fontSize: '12px', color: 'var(--text-tertiary)', marginLeft: '8px' }}>
                                ({history.length}条)
                            </span>
                        </h3>
                        <div>
                            <button
                                className="btn btn-secondary"
                                style={{ padding: '4px 8px', fontSize: '12px', marginRight: '8px' }}
                                onClick={() => setShowHistory(!showHistory)}
                            >
                                {showHistory ? '收起' : '展开'}
                            </button>
                            <button
                                className="btn btn-secondary"
                                style={{ padding: '4px 8px', fontSize: '12px', color: 'var(--danger)' }}
                                onClick={handleClearAll}
                            >
                                清空
                            </button>
                        </div>
                    </div>
                    {showHistory && (
                        <div className="history-list">
                            {history.map((item) => (
                                <div key={item.id} className="history-item" style={{
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'center',
                                    padding: '10px 12px',
                                    backgroundColor: 'var(--bg-tertiary)',
                                    borderRadius: '8px',
                                    marginBottom: '8px',
                                    cursor: 'pointer',
                                    transition: 'all 0.2s'
                                }}
                                    onClick={() => handleHistoryClick(item.id)}
                                >
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                                        <div>
                                            <span style={{ fontWeight: '600', color: 'var(--text-primary)' }}>
                                                {item.stock_name}
                                            </span>
                                            <span style={{ color: 'var(--text-tertiary)', marginLeft: '8px', fontSize: '12px' }}>
                                                {item.stock_code}
                                            </span>
                                            {item.analysis_type === 'deep' && (
                                                <span style={{
                                                    marginLeft: '8px',
                                                    fontSize: '10px',
                                                    padding: '2px 6px',
                                                    borderRadius: '4px',
                                                    backgroundColor: 'var(--accent)',
                                                    color: 'white'
                                                }}>
                                                    深度
                                                </span>
                                            )}
                                        </div>
                                        <span style={{
                                            fontSize: '12px',
                                            padding: '2px 8px',
                                            borderRadius: '4px',
                                            backgroundColor: getRatingColor(item.rating) + '20',
                                            color: getRatingColor(item.rating)
                                        }}>
                                            {item.rating}
                                        </span>
                                    </div>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                                        <span style={{ color: 'var(--text-tertiary)', fontSize: '12px' }}>
                                            {formatDate(item.created_at)}
                                        </span>
                                        <button
                                            className="btn btn-secondary"
                                            style={{ padding: '4px 8px', fontSize: '12px' }}
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                handleDeleteHistory(item.id);
                                            }}
                                        >
                                            🗑️
                                        </button>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}

            {/* Error Message */}
            {error && (
                <div className="message error">
                    ⚠️ {error}
                </div>
            )}

            {/* Loading */}
            {loading && (
                <div className="card">
                    <div className="loading">
                        <div className="loading-spinner"></div>
                        <span style={{ marginLeft: '12px' }}>正在进行 5 支柱分析...</span>
                    </div>
                </div>
            )}

            {/* Analysis Result */}
            {result && (
                <div className="stock-card">
                    {/* Header */}
                    <div className="stock-card-header">
                        <div>
                            <div className="stock-name">{result.quote.name}</div>
                            <div className="stock-code">
                                {result.quote.code} · {result.quote.market === 'A' ? 'A股' : result.quote.market === 'HK' ? '港股' : '美股'}
                            </div>
                        </div>
                        <div className="stock-price-row">
                            <span className="stock-price" style={{ color: result.quote.change >= 0 ? 'var(--success)' : 'var(--danger)' }}>
                                {result.quote.price.toFixed(2)}
                            </span>
                            <span className={`stock-change ${result.quote.change >= 0 ? 'positive' : 'negative'}`} style={{ color: result.quote.change >= 0 ? 'var(--success)' : 'var(--danger)' }}>
                                {result.quote.change >= 0 ? '▲' : '▼'} {Math.abs(result.quote.change_percent).toFixed(2)}%
                            </span>
                        </div>
                    </div>

                    {/* 深度分析按钮 */}
                    <div style={{
                        padding: '12px 20px',
                        borderBottom: '1px solid var(--border)'
                    }}>
                        <button
                            onClick={() => navigate(`/deep-analysis/${result.quote.code}`)}
                            style={{
                                width: '100%',
                                padding: '12px 20px',
                                background: 'var(--accent)',
                                border: 'none',
                                borderRadius: '10px',
                                color: 'white',
                                fontSize: '15px',
                                fontWeight: '600',
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                gap: '8px',
                                transition: 'opacity 0.2s'
                            }}
                            onMouseOver={(e) => {
                                e.currentTarget.style.opacity = '0.85';
                            }}
                            onMouseOut={(e) => {
                                e.currentTarget.style.opacity = '1';
                            }}
                        >
                            <span>🔬</span>
                            <span>深度价值投资分析</span>
                            <span style={{ fontSize: '12px', opacity: 0.8 }}>（DCF估值·质量评分·完整研报）</span>
                        </button>
                    </div>

                    <div className="stock-card-body">
                        {/* Technical Indicators */}
                        <div style={{ marginBottom: '24px' }}>
                            <h3 className="section-title">📊 技术指标</h3>
                            <div className="indicators-grid">
                                <div className="indicator-item">
                                    <div className="indicator-label">MA5</div>
                                    <div className="indicator-value">{result.indicators.ma5}</div>
                                </div>
                                <div className="indicator-item">
                                    <div className="indicator-label">MA10</div>
                                    <div className="indicator-value">{result.indicators.ma10}</div>
                                </div>
                                <div className="indicator-item">
                                    <div className="indicator-label">MA20</div>
                                    <div className="indicator-value">{result.indicators.ma20}</div>
                                </div>
                                <div className="indicator-item">
                                    <div className="indicator-label">RSI</div>
                                    <div className="indicator-value" style={{
                                        color: result.indicators.rsi > 70 ? 'var(--danger)' : result.indicators.rsi < 30 ? 'var(--success)' : 'inherit'
                                    }}>
                                        {result.indicators.rsi}
                                    </div>
                                </div>
                                <div className="indicator-item">
                                    <div className="indicator-label">MACD</div>
                                    <div className="indicator-value" style={{
                                        color: result.indicators.macd > result.indicators.macd_signal ? 'var(--success)' : 'var(--danger)'
                                    }}>
                                        {result.indicators.macd > result.indicators.macd_signal ? '金叉' : '死叉'}
                                    </div>
                                </div>
                                <div className="indicator-item">
                                    <div className="indicator-label">KDJ-K</div>
                                    <div className="indicator-value">{result.indicators.kdj_k}</div>
                                </div>
                                <div className="indicator-item">
                                    <div className="indicator-label">KDJ-D</div>
                                    <div className="indicator-value">{result.indicators.kdj_d}</div>
                                </div>
                                <div className="indicator-item">
                                    <div className="indicator-label">KDJ-J</div>
                                    <div className="indicator-value">{result.indicators.kdj_j}</div>
                                </div>
                            </div>
                        </div>

                        {/* 交易理念指标 - 核心风控 */}
                        {result.indicators.buy_signal && (
                            <div style={{ marginBottom: '24px' }}>
                                <h3 className="section-title">🎯 交易理念</h3>

                                {/* 买入信号 - 大字醒目显示 */}
                                <div style={{
                                    padding: '16px',
                                    backgroundColor: result.indicators.buy_signal.includes('严禁') ? 'rgba(239, 68, 68, 0.15)' :
                                        result.indicators.buy_signal.includes('最佳') ? 'rgba(34, 197, 94, 0.15)' :
                                            result.indicators.buy_signal.includes('观望') ? 'rgba(251, 191, 36, 0.15)' :
                                                'rgba(59, 130, 246, 0.15)',
                                    borderRadius: '12px',
                                    marginBottom: '16px',
                                    textAlign: 'center'
                                }}>
                                    <div style={{ fontSize: '14px', color: 'var(--text-tertiary)', marginBottom: '4px' }}>
                                        买入信号
                                    </div>
                                    <div style={{
                                        fontSize: '20px',
                                        fontWeight: '700',
                                        color: result.indicators.buy_signal.includes('严禁') ? 'var(--danger)' :
                                            result.indicators.buy_signal.includes('最佳') ? 'var(--success)' :
                                                result.indicators.buy_signal.includes('观望') ? 'var(--warning)' :
                                                    'var(--primary)'
                                    }}>
                                        {result.indicators.buy_signal}
                                    </div>
                                </div>

                                <div className="indicators-grid">
                                    {/* 乖离率 MA5 - 核心风控 */}
                                    <div className="indicator-item" style={{
                                        backgroundColor: result.indicators.bias_ma5 > 5 ? 'rgba(239, 68, 68, 0.1)' :
                                            result.indicators.bias_ma5 > 3 ? 'rgba(251, 191, 36, 0.1)' :
                                                'transparent'
                                    }}>
                                        <div className="indicator-label">乖离率(MA5)</div>
                                        <div className="indicator-value" style={{
                                            color: result.indicators.bias_ma5 > 5 ? 'var(--danger)' :
                                                result.indicators.bias_ma5 > 3 ? 'var(--warning)' :
                                                    result.indicators.bias_ma5 < 2 ? 'var(--success)' : 'inherit'
                                        }}>
                                            {result.indicators.bias_ma5 > 0 ? '+' : ''}{result.indicators.bias_ma5}%
                                            {result.indicators.bias_ma5 > 5 && ' 🚫'}
                                        </div>
                                    </div>

                                    {/* 均线排列 */}
                                    <div className="indicator-item">
                                        <div className="indicator-label">均线排列</div>
                                        <div className="indicator-value" style={{
                                            color: result.indicators.ma_alignment?.includes('多头') ? 'var(--success)' :
                                                result.indicators.ma_alignment?.includes('空头') ? 'var(--danger)' :
                                                    'var(--warning)'
                                        }}>
                                            {result.indicators.ma_alignment || 'N/A'}
                                        </div>
                                    </div>

                                    {/* 量比 */}
                                    <div className="indicator-item">
                                        <div className="indicator-label">量比</div>
                                        <div className="indicator-value" style={{
                                            color: result.indicators.volume_ratio > 2.5 ? 'var(--warning)' :
                                                result.indicators.volume_ratio > 1.5 ? 'var(--success)' :
                                                    result.indicators.volume_ratio < 0.5 ? 'var(--text-tertiary)' : 'inherit'
                                        }}>
                                            {result.indicators.volume_ratio}
                                            {result.indicators.volume_ratio > 2.5 ? ' 放量' :
                                                result.indicators.volume_ratio < 0.5 ? ' 缩量' : ''}
                                        </div>
                                    </div>

                                    {/* 趋势强度 */}
                                    <div className="indicator-item">
                                        <div className="indicator-label">趋势强度</div>
                                        <div className="indicator-value" style={{
                                            color: result.indicators.trend_strength >= 70 ? 'var(--success)' :
                                                result.indicators.trend_strength <= 30 ? 'var(--danger)' :
                                                    'var(--warning)'
                                        }}>
                                            {result.indicators.trend_strength}/100
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Money Flow */}
                        <div style={{ marginBottom: '24px' }}>
                            <h3 className="section-title">💰 资金流向</h3>
                            <div className="grid grid-3">
                                <div className="flow-card">
                                    <div className="flow-label">今日主力</div>
                                    <div className={`flow-value ${result.money_flow.main_net_inflow_today >= 0 ? 'positive' : 'negative'}`}>
                                        {formatNumber(result.money_flow.main_net_inflow_today)}
                                    </div>
                                </div>
                                <div className="flow-card">
                                    <div className="flow-label">5日主力</div>
                                    <div className={`flow-value ${result.money_flow.main_net_inflow_5d >= 0 ? 'positive' : 'negative'}`}>
                                        {formatNumber(result.money_flow.main_net_inflow_5d)}
                                    </div>
                                </div>
                                <div className="flow-card">
                                    <div className="flow-label">趋势</div>
                                    <div className="flow-value" style={{
                                        color: result.money_flow.trend.includes('吸筹') ? 'var(--success)' :
                                            result.money_flow.trend.includes('出货') ? 'var(--danger)' : 'var(--warning)'
                                    }}>
                                        {result.money_flow.trend}
                                    </div>
                                </div>
                            </div>
                        </div>

                        {/* 5 Pillars Analysis */}
                        <div style={{ marginBottom: '24px' }}>
                            <h3 className="section-title">🔍 5 支柱分析</h3>
                            <div className="pillars-list">
                                {Object.entries(result.pillars).map(([key, value]) => (
                                    <div key={key} className="pillar-item">
                                        <div className="pillar-header">
                                            <span>{pillarIcons[key]}</span>
                                            <span>{pillarNames[key]}</span>
                                        </div>
                                        <div className="pillar-content">{value}</div>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Final Verdict - 决策仪表盘 */}
                        <div className="verdict-card">
                            {/* 核心结论 - 顶部高亮显示 */}
                            {result.verdict.core_conclusion && (
                                <div style={{
                                    padding: '16px',
                                    marginBottom: '16px',
                                    backgroundColor: result.verdict.rating?.includes('买入') ? 'rgba(34, 197, 94, 0.15)' :
                                        result.verdict.rating?.includes('卖出') ? 'rgba(239, 68, 68, 0.15)' :
                                            'rgba(251, 191, 36, 0.15)',
                                    borderRadius: '12px',
                                    borderLeft: `4px solid ${result.verdict.rating?.includes('买入') ? 'var(--success)' :
                                        result.verdict.rating?.includes('卖出') ? 'var(--danger)' :
                                            'var(--warning)'
                                        }`
                                }}>
                                    <div style={{ fontSize: '18px', fontWeight: '700' }}>
                                        {result.verdict.core_conclusion}
                                    </div>
                                </div>
                            )}

                            <div className={`verdict-rating ${getRatingClass(result.verdict.rating)}`}>
                                ⭐ {result.verdict.rating}
                            </div>

                            {/* 精确买卖点位 */}
                            <div style={{
                                display: 'grid',
                                gridTemplateColumns: 'repeat(3, 1fr)',
                                gap: '12px',
                                marginBottom: '16px'
                            }}>
                                <div style={{
                                    padding: '12px',
                                    backgroundColor: 'var(--bg-tertiary)',
                                    borderRadius: '8px',
                                    textAlign: 'center'
                                }}>
                                    <div style={{ fontSize: '12px', color: 'var(--text-tertiary)', marginBottom: '4px' }}>
                                        💰 建议买入价
                                    </div>
                                    <div style={{ fontSize: '18px', fontWeight: '700', color: 'var(--success)' }}>
                                        {result.verdict.entry_price || result.verdict.stop_loss ?
                                            (result.verdict.entry_price || (result.verdict.stop_loss * 1.03).toFixed(2)) : 'N/A'}
                                    </div>
                                </div>
                                <div style={{
                                    padding: '12px',
                                    backgroundColor: 'var(--bg-tertiary)',
                                    borderRadius: '8px',
                                    textAlign: 'center'
                                }}>
                                    <div style={{ fontSize: '12px', color: 'var(--text-tertiary)', marginBottom: '4px' }}>
                                        🛡️ 止损价
                                    </div>
                                    <div style={{ fontSize: '18px', fontWeight: '700', color: 'var(--danger)' }}>
                                        {result.verdict.stop_loss || 'N/A'}
                                    </div>
                                </div>
                                <div style={{
                                    padding: '12px',
                                    backgroundColor: 'var(--bg-tertiary)',
                                    borderRadius: '8px',
                                    textAlign: 'center'
                                }}>
                                    <div style={{ fontSize: '12px', color: 'var(--text-tertiary)', marginBottom: '4px' }}>
                                        🎯 目标价
                                    </div>
                                    <div style={{ fontSize: '18px', fontWeight: '700', color: 'var(--primary)' }}>
                                        {result.verdict.target_price || 'N/A'}
                                    </div>
                                </div>
                            </div>

                            {/* 持仓/空仓分类建议 */}
                            {(result.verdict.advice_for_holders || result.verdict.advice_for_watchers) && (
                                <div style={{
                                    display: 'grid',
                                    gridTemplateColumns: 'repeat(2, 1fr)',
                                    gap: '12px',
                                    marginBottom: '16px'
                                }}>
                                    <div style={{
                                        padding: '12px',
                                        backgroundColor: 'rgba(34, 197, 94, 0.1)',
                                        borderRadius: '8px'
                                    }}>
                                        <div style={{ fontSize: '12px', color: 'var(--success)', marginBottom: '4px', fontWeight: '600' }}>
                                            📈 持仓者建议
                                        </div>
                                        <div style={{ fontSize: '14px' }}>
                                            {result.verdict.advice_for_holders || '继续持有'}
                                        </div>
                                    </div>
                                    <div style={{
                                        padding: '12px',
                                        backgroundColor: 'rgba(59, 130, 246, 0.1)',
                                        borderRadius: '8px'
                                    }}>
                                        <div style={{ fontSize: '12px', color: 'var(--primary)', marginBottom: '4px', fontWeight: '600' }}>
                                            👀 空仓者建议
                                        </div>
                                        <div style={{ fontSize: '14px' }}>
                                            {result.verdict.advice_for_watchers || '等待时机'}
                                        </div>
                                    </div>
                                </div>
                            )}

                            {/* 检查清单 */}
                            {result.verdict.checklist && result.verdict.checklist.length > 0 && (
                                <div style={{ marginBottom: '16px' }}>
                                    <div style={{ fontSize: '14px', fontWeight: '600', marginBottom: '8px' }}>
                                        📋 检查清单
                                    </div>
                                    <div style={{
                                        backgroundColor: 'var(--bg-tertiary)',
                                        borderRadius: '8px',
                                        padding: '12px'
                                    }}>
                                        {result.verdict.checklist.map((item, idx) => (
                                            <div key={idx} style={{
                                                padding: '4px 0',
                                                borderBottom: idx < result.verdict.checklist.length - 1 ? '1px solid var(--border)' : 'none'
                                            }}>
                                                {item}
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {/* 风险因素 */}
                            {result.verdict.risk_factors && result.verdict.risk_factors.length > 0 && (
                                <div style={{ marginBottom: '16px' }}>
                                    <div style={{ fontSize: '14px', fontWeight: '600', marginBottom: '8px', color: 'var(--danger)' }}>
                                        ⚠️ 风险因素
                                    </div>
                                    <div style={{
                                        backgroundColor: 'rgba(239, 68, 68, 0.1)',
                                        borderRadius: '8px',
                                        padding: '12px'
                                    }}>
                                        {result.verdict.risk_factors.map((risk, idx) => (
                                            <div key={idx} style={{ padding: '4px 0' }}>
                                                • {risk}
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            <div className="verdict-items">
                                <div className="verdict-item">
                                    <div className="verdict-label">🔮 Pre-Mortem</div>
                                    <div className="verdict-value">{result.verdict.pre_mortem}</div>
                                </div>
                                <div className="verdict-item">
                                    <div className="verdict-label">📍 周期位置</div>
                                    <div className="verdict-value">{result.verdict.cycle}</div>
                                </div>
                                <div className="verdict-item">
                                    <div className="verdict-label">💡 核心理由</div>
                                    <div className="verdict-value">{result.verdict.why}</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

export default Analysis;
