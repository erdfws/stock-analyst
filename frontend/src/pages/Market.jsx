import { useState, useEffect } from 'react';
import { api } from '../services/api';

function Market() {
    const [indices, setIndices] = useState([]);
    const [analysis, setAnalysis] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        setLoading(true);
        setError(null);
        try {
            const [overviewRes, analysisRes] = await Promise.all([
                api.getMarketOverview(),
                api.getMarketAnalysis()
            ]);
            setIndices(overviewRes.indices || []);
            setAnalysis(analysisRes);
        } catch (err) {
            setError('无法获取市场数据，请检查网络连接');
            console.error(err);
        } finally {
            setLoading(false);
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
            <div>
                <div className="page-header">
                    <h1 className="page-title">🌍 大盘行情</h1>
                </div>
                <div className="card">
                    <div className="loading">
                        <div className="loading-spinner"></div>
                        <span style={{ marginLeft: '12px' }}>正在获取市场数据，请稍候...</span>
                    </div>
                    <p style={{ textAlign: 'center', color: 'var(--text-tertiary)', marginTop: '16px' }}>
                        如果长时间无响应，可能是网络问题
                    </p>
                </div>
            </div>
        );
    }

    return (
        <div>
            <div className="page-header">
                <h1 className="page-title">🌍 大盘行情</h1>
                <button className="btn btn-secondary" onClick={loadData}>
                    🔄 刷新
                </button>
            </div>

            {error && (
                <div className="message error">
                    ⚠️ {error}
                    <button
                        className="btn btn-secondary"
                        style={{ marginLeft: '16px' }}
                        onClick={loadData}
                    >
                        重试
                    </button>
                </div>
            )}

            {/* 主要指数 */}
            {indices.length > 0 && (
                <div className="card" style={{ marginBottom: '24px' }}>
                    <h3 className="section-title">📊 主要指数</h3>
                    <div className="grid grid-3" style={{ marginTop: '16px' }}>
                        {indices.map((index, i) => (
                            <div key={i} className="index-card" style={{
                                padding: '20px',
                                backgroundColor: 'var(--bg-tertiary)',
                                borderRadius: '12px',
                                textAlign: 'center'
                            }}>
                                <div style={{
                                    fontSize: '14px',
                                    color: 'var(--text-secondary)',
                                    marginBottom: '8px'
                                }}>
                                    {index.name}
                                </div>
                                <div style={{
                                    fontSize: '24px',
                                    fontWeight: '700',
                                    color: index.change >= 0 ? 'var(--success)' : 'var(--danger)'
                                }}>
                                    {index.price?.toFixed(2) || '-'}
                                </div>
                                <div style={{
                                    fontSize: '14px',
                                    marginTop: '4px',
                                    color: index.change >= 0 ? 'var(--success)' : 'var(--danger)'
                                }}>
                                    {index.change >= 0 ? '▲' : '▼'} {Math.abs(index.change_percent || 0).toFixed(2)}%
                                </div>
                                {index.volume && (
                                    <div style={{
                                        fontSize: '12px',
                                        marginTop: '8px',
                                        color: 'var(--text-tertiary)'
                                    }}>
                                        成交量: {formatNumber(index.volume)}
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* AI 市场分析 */}
            {analysis && (
                <div className="card">
                    <h3 className="section-title">🤖 AI 市场分析</h3>
                    <div style={{ marginTop: '16px' }}>
                        {analysis.summary && (
                            <div style={{
                                padding: '16px',
                                backgroundColor: 'var(--bg-tertiary)',
                                borderRadius: '8px',
                                marginBottom: '16px',
                                lineHeight: '1.6'
                            }}>
                                {analysis.summary}
                            </div>
                        )}

                        {analysis.key_points && analysis.key_points.length > 0 && (
                            <div style={{ marginBottom: '16px' }}>
                                <h4 style={{ marginBottom: '12px', color: 'var(--text-secondary)' }}>
                                    📌 关键要点
                                </h4>
                                <ul style={{
                                    listStyle: 'none',
                                    padding: 0,
                                    display: 'flex',
                                    flexDirection: 'column',
                                    gap: '8px'
                                }}>
                                    {analysis.key_points.map((point, i) => (
                                        <li key={i} style={{
                                            padding: '12px 16px',
                                            backgroundColor: 'var(--bg-tertiary)',
                                            borderRadius: '8px',
                                            borderLeft: '3px solid var(--accent-primary)'
                                        }}>
                                            {point}
                                        </li>
                                    ))}
                                </ul>
                            </div>
                        )}

                        {analysis.outlook && (
                            <div style={{
                                padding: '16px',
                                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                                borderRadius: '8px',
                                border: '1px solid rgba(99, 102, 241, 0.2)'
                            }}>
                                <strong>📈 市场展望：</strong> {analysis.outlook}
                            </div>
                        )}
                    </div>
                </div>
            )}

            {/* 无数据提示 */}
            {!loading && indices.length === 0 && !error && (
                <div className="card" style={{ textAlign: 'center', padding: '40px' }}>
                    <p style={{ color: 'var(--text-tertiary)' }}>暂无市场数据</p>
                    <button className="btn btn-primary" style={{ marginTop: '16px' }} onClick={loadData}>
                        重新加载
                    </button>
                </div>
            )}
        </div>
    );
}

export default Market;
