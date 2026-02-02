import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import './DeepAnalysis.css';

function DeepAnalysis() {
    const { code } = useParams();
    const navigate = useNavigate();
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);
    const [progress, setProgress] = useState('');
    const [expandedSections, setExpandedSections] = useState({});

    const toggleSection = (section) => {
        setExpandedSections(prev => ({
            ...prev,
            [section]: !prev[section]
        }));
    };

    const runDeepAnalysis = async () => {
        setLoading(true);
        setError(null);
        setProgress('正在收集数据...');

        try {
            setProgress('正在执行深度分析（约需 30-60 秒）...');
            const data = await api.deepAnalyzeStock(code);

            setResult(data);
            setProgress('');

            // 默认展开所有五大支柱
            setExpandedSections({
                accounting: true,
                market: true,
                investment: true,
                regulatory: true,
                ecosystem: true
            });
        } catch (err) {
            setError(err.message);
            setProgress('');
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        if (code) {
            runDeepAnalysis();
        }
    }, [code]);

    const getRatingColor = (rating) => {
        if (rating?.includes('买入') || rating?.includes('Buy')) return 'var(--success)';
        if (rating?.includes('卖出') || rating?.includes('Sell')) return 'var(--danger)';
        return 'var(--warning)';
    };

    const getGradeColor = (grade) => {
        if (grade?.startsWith('A')) return 'var(--success)';
        if (grade?.startsWith('B')) return 'var(--primary)';
        if (grade?.startsWith('C')) return 'var(--warning)';
        return 'var(--danger)';
    };

    const renderProgressBar = (value, max = 100, label) => (
        <div className="progress-bar-container">
            <div className="progress-bar-label">
                <span>{label}</span>
                <span>{value}/{max}</span>
            </div>
            <div className="progress-bar-track">
                <div
                    className="progress-bar-fill"
                    style={{
                        width: `${(value / max) * 100}%`,
                        backgroundColor: value >= 70 ? 'var(--success)' :
                            value >= 50 ? 'var(--warning)' : 'var(--danger)'
                    }}
                />
            </div>
        </div>
    );

    return (
        <div className="deep-analysis-container">
            {/* Header */}
            <div className="deep-analysis-header">
                <button className="back-button" onClick={() => navigate(`/analysis/${code}`)}>
                    ← 返回普通分析
                </button>
                <h1>📊 深度投资分析</h1>
                <p className="subtitle">基于价值投资框架的完整研究报告</p>
            </div>

            {/* Loading State */}
            {loading && (
                <div className="loading-state">
                    <div className="loading-spinner-large" />
                    <p className="loading-text">{progress}</p>
                    <div className="loading-steps">
                        <div className="step">📈 收集市场数据</div>
                        <div className="step">💰 计算内在价值</div>
                        <div className="step">📊 质量因子评分</div>
                        <div className="step">🔍 技术形态分析</div>
                        <div className="step">🤖 AI 深度分析</div>
                    </div>
                </div>
            )}

            {/* Error State */}
            {error && (
                <div className="error-state">
                    <p>❌ {error}</p>
                    <button onClick={runDeepAnalysis}>重试</button>
                </div>
            )}

            {/* Results */}
            {result && !loading && (
                <div className="deep-analysis-results">
                    {/* Stock Header */}
                    <div className="stock-header-card">
                        <div className="stock-info">
                            <h2>{result.stock_name}</h2>
                            <span className="stock-code">{result.stock_code}</span>
                        </div>
                        <div className="stock-price">
                            <span className="price">{result.current_price?.toFixed(2)}</span>
                            <span className={`change ${result.change_percent >= 0 ? 'positive' : 'negative'}`}>
                                {result.change_percent >= 0 ? '+' : ''}{result.change_percent?.toFixed(2)}%
                            </span>
                        </div>
                        <div className="analysis-meta">
                            <span>分析耗时: {result.analysis_duration_seconds}s</span>
                            <span>{new Date(result.analyzed_at).toLocaleString()}</span>
                        </div>
                    </div>

                    {/* Final Rating Card */}
                    <div className="rating-card" style={{ borderColor: getRatingColor(result.verdict?.final_rating) }}>
                        <div className="rating-header">
                            <span className="rating-badge" style={{ backgroundColor: getRatingColor(result.verdict?.final_rating) }}>
                                ⭐ {result.verdict?.final_rating}
                            </span>
                            <span className="cycle-badge">{result.verdict?.cycle_position}</span>
                        </div>
                        <p className="rating-reason">{result.verdict?.rating_reason}</p>
                        <div className="price-targets">
                            <div className="target-item">
                                <span className="target-label">💰 建议买入</span>
                                <span className="target-value" style={{ color: 'var(--success)' }}>
                                    {result.verdict?.buy_price || 'N/A'}
                                </span>
                            </div>
                            <div className="target-item">
                                <span className="target-label">🛡️ 止损价</span>
                                <span className="target-value" style={{ color: 'var(--danger)' }}>
                                    {result.verdict?.stop_loss || 'N/A'}
                                </span>
                            </div>
                            <div className="target-item">
                                <span className="target-label">🎯 目标价</span>
                                <span className="target-value" style={{ color: 'var(--primary)' }}>
                                    {result.verdict?.target_price || 'N/A'}
                                </span>
                            </div>
                        </div>

                        {/* Conviction Level Badge */}
                        {result.conviction_level && (
                            <div style={{
                                display: 'flex',
                                alignItems: 'center',
                                gap: '12px',
                                marginTop: '12px',
                                padding: '12px 16px',
                                background: result.conviction_level.level === 'high' ? 'rgba(34, 197, 94, 0.1)' :
                                    result.conviction_level.level === 'medium' ? 'rgba(59, 130, 246, 0.1)' :
                                        'rgba(107, 114, 128, 0.1)',
                                borderRadius: '8px'
                            }}>
                                <span style={{
                                    padding: '4px 12px',
                                    borderRadius: '20px',
                                    fontWeight: '600',
                                    fontSize: '13px',
                                    background: result.conviction_level.level === 'high' ? '#22c55e' :
                                        result.conviction_level.level === 'medium' ? '#3b82f6' : '#6b7280',
                                    color: 'white'
                                }}>
                                    {result.conviction_level.level === 'high' ? '🔥 高信念' :
                                        result.conviction_level.level === 'medium' ? '📊 中信念' : '⚡ 低信念'}
                                </span>
                                <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
                                    {result.conviction_level.reason}
                                </span>
                            </div>
                        )}

                        {/* Position Sizing */}
                        {result.position_sizing && (
                            <div style={{
                                display: 'grid',
                                gridTemplateColumns: 'repeat(3, 1fr)',
                                gap: '8px',
                                marginTop: '12px'
                            }}>
                                <div style={{
                                    padding: '10px',
                                    background: 'var(--bg-tertiary)',
                                    borderRadius: '6px',
                                    textAlign: 'center'
                                }}>
                                    <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>建议仓位</div>
                                    <div style={{ fontSize: '16px', fontWeight: '700', color: 'var(--primary)' }}>
                                        {result.position_sizing.suggested_weight}
                                    </div>
                                </div>
                                <div style={{
                                    padding: '10px',
                                    background: 'var(--bg-tertiary)',
                                    borderRadius: '6px',
                                    textAlign: 'center'
                                }}>
                                    <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>最大仓位</div>
                                    <div style={{ fontSize: '16px', fontWeight: '700', color: 'var(--warning)' }}>
                                        {result.position_sizing.max_weight}
                                    </div>
                                </div>
                                <div style={{
                                    padding: '10px',
                                    background: 'var(--bg-tertiary)',
                                    borderRadius: '6px',
                                    textAlign: 'center'
                                }}>
                                    <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>建仓策略</div>
                                    <div style={{ fontSize: '11px', color: 'var(--text-secondary)', marginTop: '2px' }}>
                                        {result.position_sizing.scaling_strategy}
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>

                    {/* Value Investing Metrics */}
                    <div className="metrics-grid">
                        {/* Intrinsic Value Card */}
                        <div className="metric-card">
                            <h3>💎 内在价值估算</h3>
                            <div className="valuation-status" style={{
                                color: result.intrinsic_value?.valuation_status?.includes('低估') ? 'var(--success)' :
                                    result.intrinsic_value?.valuation_status?.includes('高估') ? 'var(--danger)' : 'var(--warning)'
                            }}>
                                {result.intrinsic_value?.valuation_status}
                            </div>
                            <div className="valuation-grid">
                                <div className="valuation-item">
                                    <span className="label">DCF 估值</span>
                                    <span className="value">{result.intrinsic_value?.dcf_value || 'N/A'}</span>
                                </div>
                                <div className="valuation-item">
                                    <span className="label">Graham 估值</span>
                                    <span className="value">{result.intrinsic_value?.graham_value || 'N/A'}</span>
                                </div>
                                <div className="valuation-item">
                                    <span className="label">历史 PE 估值</span>
                                    <span className="value">{result.intrinsic_value?.historical_pe_value || 'N/A'}</span>
                                </div>
                                <div className="valuation-item">
                                    <span className="label">平均内在价值</span>
                                    <span className="value highlight">{result.intrinsic_value?.average_intrinsic_value || 'N/A'}</span>
                                </div>
                            </div>
                            <div className="margin-of-safety">
                                <span>安全边际</span>
                                <span className={`mos-value ${result.intrinsic_value?.margin_of_safety >= 0 ? 'positive' : 'negative'}`}>
                                    {result.intrinsic_value?.margin_of_safety}%
                                </span>
                            </div>
                        </div>

                        {/* Quality Score Card */}
                        <div className="metric-card">
                            <h3>🏆 质量因子评分</h3>
                            <div className="quality-grade" style={{ color: getGradeColor(result.quality_score?.grade) }}>
                                {result.quality_score?.grade}
                            </div>
                            <div className="quality-breakdown">
                                {renderProgressBar(result.quality_score?.profitability, 100, '盈利能力')}
                                {renderProgressBar(result.quality_score?.stability, 100, '稳定性')}
                                {renderProgressBar(result.quality_score?.growth, 100, '成长性')}
                                {renderProgressBar(result.quality_score?.financial_health, 100, '财务健康')}
                                {renderProgressBar(result.quality_score?.dividend, 100, '分红能力')}
                            </div>
                            <div className="total-score">
                                综合评分: <strong>{result.quality_score?.total}/100</strong>
                            </div>
                        </div>

                        {/* Industry Comparison Card */}
                        {result.industry_comparison && (
                            <div className="metric-card">
                                <h3>📊 行业对比</h3>
                                <div style={{
                                    fontSize: '13px',
                                    color: 'var(--text-tertiary)',
                                    marginBottom: '12px'
                                }}>
                                    {result.industry_comparison.sector} | {result.industry_comparison.industry}
                                </div>
                                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '12px' }}>
                                    {/* PE Comparison */}
                                    <div style={{
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: '8px',
                                        padding: '12px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '12px', color: 'var(--text-tertiary)' }}>PE 市盈率</div>
                                        <div style={{ fontSize: '18px', fontWeight: '700', margin: '4px 0' }}>
                                            {result.industry_comparison.current?.pe?.toFixed(1) || 'N/A'}
                                        </div>
                                        <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>
                                            行业均值: {result.industry_comparison.sector_avg?.pe}
                                        </div>
                                        <div style={{
                                            fontSize: '10px',
                                            marginTop: '4px',
                                            color: result.industry_comparison.valuation_level?.pe_level?.includes('低') ? '#22c55e' :
                                                result.industry_comparison.valuation_level?.pe_level?.includes('高') ? '#ef4444' : 'inherit'
                                        }}>
                                            {result.industry_comparison.valuation_level?.pe_level}
                                        </div>
                                    </div>

                                    {/* PB Comparison */}
                                    <div style={{
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: '8px',
                                        padding: '12px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '12px', color: 'var(--text-tertiary)' }}>PB 市净率</div>
                                        <div style={{ fontSize: '18px', fontWeight: '700', margin: '4px 0' }}>
                                            {result.industry_comparison.current?.pb?.toFixed(2) || 'N/A'}
                                        </div>
                                        <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>
                                            行业均值: {result.industry_comparison.sector_avg?.pb}
                                        </div>
                                        <div style={{
                                            fontSize: '10px',
                                            marginTop: '4px',
                                            color: result.industry_comparison.valuation_level?.pb_level?.includes('低') ? '#22c55e' :
                                                result.industry_comparison.valuation_level?.pb_level?.includes('高') ? '#ef4444' : 'inherit'
                                        }}>
                                            {result.industry_comparison.valuation_level?.pb_level}
                                        </div>
                                    </div>
                                </div>
                                <div style={{
                                    marginTop: '12px',
                                    padding: '8px 12px',
                                    background: 'var(--bg-tertiary)',
                                    borderRadius: '6px',
                                    fontSize: '13px'
                                }}>
                                    📌 {result.industry_comparison.valuation_summary}
                                </div>
                            </div>
                        )}

                        {/* Technical Pattern Card */}
                        <div className="metric-card">
                            <h3>📈 技术形态分析</h3>
                            <div className="pattern-info">
                                <span className={`pattern-badge ${result.technical_pattern?.pattern_type === '看涨' ? 'bullish' :
                                    result.technical_pattern?.pattern_type === '看跌' ? 'bearish' : 'neutral'}`}>
                                    {result.technical_pattern?.pattern_name}
                                </span>
                                <span className="signal-badge">
                                    {result.technical_pattern?.technical_signal}
                                </span>
                            </div>
                            <div className="levels-grid">
                                <div className="levels-section">
                                    <span className="levels-label">阻力位</span>
                                    {result.technical_pattern?.resistance_levels?.map((level, i) => (
                                        <span key={i} className="level-tag resistance">{level}</span>
                                    ))}
                                </div>
                                <div className="levels-section">
                                    <span className="levels-label">支撑位</span>
                                    {result.technical_pattern?.support_levels?.map((level, i) => (
                                        <span key={i} className="level-tag support">{level}</span>
                                    ))}
                                </div>
                            </div>
                            <p className="volume-analysis">{result.technical_pattern?.volume_analysis}</p>
                            {renderProgressBar(result.technical_pattern?.technical_score, 100, '技术评分')}
                        </div>

                        {/* Beta Correlation Card */}
                        {result.beta_correlation && (
                            <div className="metric-card">
                                <h3>📉 Beta 与大盘相关性</h3>
                                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '12px', marginBottom: '12px' }}>
                                    <div style={{
                                        padding: '12px',
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: '8px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>Beta 系数</div>
                                        <div style={{
                                            fontSize: '24px',
                                            fontWeight: '700',
                                            color: result.beta_correlation.beta > 1.0 ? '#ef4444' : '#22c55e'
                                        }}>
                                            {result.beta_correlation.beta || 'N/A'}
                                        </div>
                                    </div>
                                    <div style={{
                                        padding: '12px',
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: '8px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>与{result.beta_correlation.index_name}相关性</div>
                                        <div style={{ fontSize: '24px', fontWeight: '700' }}>
                                            {result.beta_correlation.correlation || 'N/A'}
                                        </div>
                                    </div>
                                </div>
                                <div style={{
                                    padding: '10px 14px',
                                    background: result.beta_correlation.beta > 1.0 ? 'rgba(239, 68, 68, 0.1)' : 'rgba(34, 197, 94, 0.1)',
                                    borderRadius: '6px',
                                    fontSize: '13px'
                                }}>
                                    <span style={{ fontWeight: '600' }}>{result.beta_correlation.risk_level}</span>
                                    <span style={{ marginLeft: '8px', color: 'var(--text-secondary)' }}>
                                        {result.beta_correlation.risk_warning}
                                    </span>
                                </div>
                            </div>
                        )}

                        {/* Market Sentiment Card */}
                        {result.market_sentiment && (
                            <div className="metric-card">
                                <h3>🌡️ 市场情绪温度计</h3>
                                <div style={{ textAlign: 'center', padding: '12px 0' }}>
                                    <div style={{
                                        fontSize: '48px',
                                        fontWeight: '700',
                                        background: `linear-gradient(135deg, 
                                            ${result.market_sentiment.fear_greed_score < 30 ? '#22c55e' :
                                                result.market_sentiment.fear_greed_score < 50 ? '#84cc16' :
                                                    result.market_sentiment.fear_greed_score < 70 ? '#eab308' : '#ef4444'}, 
                                            ${result.market_sentiment.fear_greed_score < 30 ? '#16a34a' :
                                                result.market_sentiment.fear_greed_score < 50 ? '#65a30d' :
                                                    result.market_sentiment.fear_greed_score < 70 ? '#ca8a04' : '#dc2626'})`,
                                        WebkitBackgroundClip: 'text',
                                        WebkitTextFillColor: 'transparent',
                                        backgroundClip: 'text'
                                    }}>
                                        {result.market_sentiment.fear_greed_score}
                                    </div>
                                    <div style={{
                                        fontSize: '16px',
                                        fontWeight: '600',
                                        marginTop: '4px'
                                    }}>
                                        {result.market_sentiment.sentiment_level}
                                    </div>
                                </div>
                                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginTop: '12px' }}>
                                    <div style={{
                                        padding: '8px 12px',
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: '6px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>VIX 波动率</div>
                                        <div style={{ fontSize: '16px', fontWeight: '600' }}>
                                            {result.market_sentiment.vix || 'N/A'}
                                        </div>
                                        <div style={{ fontSize: '10px', color: 'var(--text-secondary)' }}>
                                            {result.market_sentiment.vix_status}
                                        </div>
                                    </div>
                                    <div style={{
                                        padding: '8px 12px',
                                        background: result.market_sentiment.fear_greed_score < 45 ? 'rgba(34, 197, 94, 0.1)' : 'rgba(239, 68, 68, 0.1)',
                                        borderRadius: '6px',
                                        fontSize: '12px',
                                        display: 'flex',
                                        alignItems: 'center',
                                        justifyContent: 'center'
                                    }}>
                                        {result.market_sentiment.timing_advice}
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Catalyst Calendar Card */}
                        {result.catalyst_calendar && result.catalyst_calendar.upcoming_catalysts?.length > 0 && (
                            <div className="metric-card">
                                <h3>📅 催化剂日历</h3>
                                <div style={{ display: 'grid', gap: '8px' }}>
                                    {result.catalyst_calendar.upcoming_catalysts.map((catalyst, i) => (
                                        <div key={i} style={{
                                            display: 'flex',
                                            alignItems: 'center',
                                            justifyContent: 'space-between',
                                            padding: '10px 14px',
                                            background: catalyst.impact === '高' ? 'rgba(239, 68, 68, 0.08)' : 'var(--bg-tertiary)',
                                            borderRadius: '6px',
                                            borderLeft: `3px solid ${catalyst.impact === '高' ? '#ef4444' : '#3b82f6'}`
                                        }}>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                                                <span style={{ fontSize: '18px' }}>{catalyst.emoji}</span>
                                                <div>
                                                    <div style={{ fontWeight: '500', fontSize: '13px' }}>{catalyst.event}</div>
                                                    <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>
                                                        影响: {catalyst.impact}
                                                    </div>
                                                </div>
                                            </div>
                                            <div style={{
                                                fontSize: '12px',
                                                fontWeight: '600',
                                                color: 'var(--primary)'
                                            }}>
                                                {catalyst.date}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                                {result.catalyst_calendar.has_earnings_soon && (
                                    <div style={{
                                        marginTop: '10px',
                                        padding: '8px 12px',
                                        background: 'rgba(239, 68, 68, 0.1)',
                                        borderRadius: '6px',
                                        fontSize: '12px',
                                        color: '#ef4444'
                                    }}>
                                        ⚠️ 财报即将发布，注意波动风险
                                    </div>
                                )}
                            </div>
                        )}

                        {/* Scenario Analysis Card */}
                        {result.scenario_analysis && (
                            <div className="metric-card scenario-card">
                                <h3>🎯 三情景分析</h3>
                                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px' }}>
                                    {/* Bull Case */}
                                    <div style={{
                                        background: 'rgba(34, 197, 94, 0.1)',
                                        border: '1px solid rgba(34, 197, 94, 0.3)',
                                        borderRadius: '8px',
                                        padding: '12px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '24px', marginBottom: '8px' }}>🚀</div>
                                        <div style={{ fontWeight: '600', color: '#22c55e', marginBottom: '4px' }}>乐观情景</div>
                                        <div style={{ fontSize: '20px', fontWeight: '700', color: '#22c55e' }}>
                                            ¥{result.scenario_analysis.bull_case?.target_price || 'N/A'}
                                        </div>
                                        <div style={{ fontSize: '12px', color: 'var(--text-tertiary)', marginTop: '4px' }}>
                                            概率: {result.scenario_analysis.bull_case?.probability || '25-35%'}
                                        </div>
                                        <div style={{ fontSize: '11px', color: 'var(--text-secondary)', marginTop: '8px', lineHeight: 1.4 }}>
                                            {result.scenario_analysis.bull_case?.trigger || ''}
                                        </div>
                                    </div>

                                    {/* Base Case */}
                                    <div style={{
                                        background: 'rgba(59, 130, 246, 0.1)',
                                        border: '1px solid rgba(59, 130, 246, 0.3)',
                                        borderRadius: '8px',
                                        padding: '12px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '24px', marginBottom: '8px' }}>📊</div>
                                        <div style={{ fontWeight: '600', color: '#3b82f6', marginBottom: '4px' }}>基准情景</div>
                                        <div style={{ fontSize: '20px', fontWeight: '700', color: '#3b82f6' }}>
                                            ¥{result.scenario_analysis.base_case?.target_price || 'N/A'}
                                        </div>
                                        <div style={{ fontSize: '12px', color: 'var(--text-tertiary)', marginTop: '4px' }}>
                                            概率: {result.scenario_analysis.base_case?.probability || '40-50%'}
                                        </div>
                                        <div style={{ fontSize: '11px', color: 'var(--text-secondary)', marginTop: '8px', lineHeight: 1.4 }}>
                                            {result.scenario_analysis.base_case?.trigger || ''}
                                        </div>
                                    </div>

                                    {/* Bear Case */}
                                    <div style={{
                                        background: 'rgba(239, 68, 68, 0.1)',
                                        border: '1px solid rgba(239, 68, 68, 0.3)',
                                        borderRadius: '8px',
                                        padding: '12px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '24px', marginBottom: '8px' }}>⚠️</div>
                                        <div style={{ fontWeight: '600', color: '#ef4444', marginBottom: '4px' }}>悲观情景</div>
                                        <div style={{ fontSize: '20px', fontWeight: '700', color: '#ef4444' }}>
                                            ¥{result.scenario_analysis.bear_case?.target_price || 'N/A'}
                                        </div>
                                        <div style={{ fontSize: '12px', color: 'var(--text-tertiary)', marginTop: '4px' }}>
                                            概率: {result.scenario_analysis.bear_case?.probability || '15-25%'}
                                        </div>
                                        <div style={{ fontSize: '11px', color: 'var(--text-secondary)', marginTop: '8px', lineHeight: 1.4 }}>
                                            {result.scenario_analysis.bear_case?.trigger || ''}
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Exit Strategy Card */}
                        {result.exit_strategy && (
                            <div className="metric-card">
                                <h3>🚪 退出策略</h3>
                                <div style={{ display: 'grid', gap: '12px' }}>
                                    {/* Profit Taking */}
                                    <div>
                                        <div style={{ fontSize: '13px', fontWeight: '600', marginBottom: '8px', color: '#22c55e' }}>
                                            📈 分批止盈
                                        </div>
                                        {result.exit_strategy.profit_taking?.map((rule, i) => (
                                            <div key={i} style={{
                                                display: 'flex',
                                                justifyContent: 'space-between',
                                                padding: '6px 10px',
                                                background: 'rgba(34, 197, 94, 0.05)',
                                                borderRadius: '4px',
                                                marginBottom: '4px',
                                                fontSize: '12px'
                                            }}>
                                                <span>{rule.at_return}</span>
                                                <span style={{ color: '#22c55e' }}>{rule.action}</span>
                                            </div>
                                        ))}
                                    </div>

                                    {/* Stop Loss Rules */}
                                    <div>
                                        <div style={{ fontSize: '13px', fontWeight: '600', marginBottom: '8px', color: '#ef4444' }}>
                                            🛡️ 止损规则
                                        </div>
                                        <div style={{ fontSize: '12px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                                            <div>• 初始止损：{result.exit_strategy.stop_loss_rules?.initial_stop}</div>
                                            <div>• 移动止损：{result.exit_strategy.stop_loss_rules?.trailing_stop}</div>
                                        </div>
                                    </div>

                                    {/* Time Stop */}
                                    <div style={{
                                        padding: '8px 12px',
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: '6px',
                                        fontSize: '12px'
                                    }}>
                                        ⏰ 时间止损：{result.exit_strategy.time_stop}
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Opportunity Cost Card */}
                        {result.opportunity_cost && (
                            <div className="metric-card">
                                <h3>⚖️ 机会成本分析</h3>
                                <div style={{
                                    display: 'grid',
                                    gridTemplateColumns: 'repeat(2, 1fr)',
                                    gap: '12px',
                                    marginBottom: '12px'
                                }}>
                                    <div style={{
                                        padding: '12px',
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: '8px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>预期年化收益</div>
                                        <div style={{ fontSize: '18px', fontWeight: '700', color: 'var(--primary)' }}>
                                            {result.opportunity_cost.expected_annual_return}
                                        </div>
                                    </div>
                                    <div style={{
                                        padding: '12px',
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: '8px',
                                        textAlign: 'center'
                                    }}>
                                        <div style={{ fontSize: '11px', color: 'var(--text-tertiary)' }}>vs 无风险利率</div>
                                        <div style={{ fontSize: '18px', fontWeight: '700', color: '#22c55e' }}>
                                            {result.opportunity_cost.vs_risk_free}
                                        </div>
                                    </div>
                                </div>
                                <div style={{ fontSize: '13px', color: 'var(--text-secondary)', marginBottom: '8px' }}>
                                    📊 相对大盘：{result.opportunity_cost.vs_market_index}
                                </div>
                                <div style={{
                                    padding: '10px 14px',
                                    background: result.opportunity_cost.hurdle_rate_pass
                                        ? 'rgba(34, 197, 94, 0.1)'
                                        : 'rgba(239, 68, 68, 0.1)',
                                    borderRadius: '6px',
                                    fontSize: '13px',
                                    fontWeight: '500'
                                }}>
                                    {result.opportunity_cost.verdict}
                                </div>
                            </div>
                        )}
                    </div>

                    {/* Institutional Holdings */}
                    {result.institutional_holdings && (
                        <div className="holdings-section" style={{
                            background: 'var(--bg-secondary)',
                            borderRadius: '12px',
                            padding: '20px 24px',
                            marginBottom: '24px'
                        }}>
                            <h2 style={{ margin: '0 0 16px 0', fontSize: '18px' }}>
                                🏦 机构持仓动向
                            </h2>

                            {/* Northbound Funds */}
                            {result.institutional_holdings.northbound_holding && (
                                <div style={{
                                    background: result.institutional_holdings.northbound_holding.trend === '增持'
                                        ? 'rgba(34, 197, 94, 0.1)'
                                        : result.institutional_holdings.northbound_holding.trend === '减持'
                                            ? 'rgba(239, 68, 68, 0.1)'
                                            : 'rgba(107, 114, 128, 0.1)',
                                    borderRadius: '8px',
                                    padding: '12px 16px',
                                    marginBottom: '12px',
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'center'
                                }}>
                                    <div>
                                        <span style={{ fontWeight: '600' }}>🔗 北上资金</span>
                                        <span style={{
                                            marginLeft: '8px',
                                            color: result.institutional_holdings.northbound_holding.trend === '增持' ? '#22c55e' :
                                                result.institutional_holdings.northbound_holding.trend === '减持' ? '#ef4444' : 'inherit'
                                        }}>
                                            {result.institutional_holdings.northbound_holding.trend}
                                            ({result.institutional_holdings.northbound_holding.change_percent > 0 ? '+' : ''}
                                            {result.institutional_holdings.northbound_holding.change_percent}%)
                                        </span>
                                    </div>
                                    <div style={{ textAlign: 'right', fontSize: '13px', color: 'var(--text-secondary)' }}>
                                        持股比例: {result.institutional_holdings.northbound_holding.ratio}%
                                    </div>
                                </div>
                            )}

                            {/* Summary */}
                            <div style={{
                                fontSize: '14px',
                                color: 'var(--text-secondary)',
                                padding: '8px 0'
                            }}>
                                📊 {result.institutional_holdings.institutional_summary}
                            </div>

                            {/* Top Shareholders */}
                            {result.institutional_holdings.top_shareholders?.length > 0 && (
                                <details style={{ marginTop: '12px' }}>
                                    <summary style={{ cursor: 'pointer', fontWeight: '500', fontSize: '14px' }}>
                                        查看前十大流通股东
                                    </summary>
                                    <div style={{ marginTop: '8px', fontSize: '13px' }}>
                                        {result.institutional_holdings.top_shareholders.slice(0, 5).map((holder, i) => (
                                            <div key={i} style={{
                                                display: 'flex',
                                                justifyContent: 'space-between',
                                                padding: '6px 0',
                                                borderBottom: '1px solid var(--border-color)'
                                            }}>
                                                <span style={{ flex: 1 }}>{holder.name}</span>
                                                <span style={{ width: '80px', textAlign: 'right' }}>{holder.ratio}%</span>
                                                <span style={{
                                                    width: '60px',
                                                    textAlign: 'right',
                                                    color: holder.change.includes('增') ? '#22c55e' :
                                                        holder.change.includes('减') ? '#ef4444' : 'inherit'
                                                }}>
                                                    {holder.change || '-'}
                                                </span>
                                            </div>
                                        ))}
                                    </div>
                                </details>
                            )}
                        </div>
                    )}

                    {/* Latest News */}
                    {result.news && result.news.items && result.news.items.length > 0 && (
                        <div className="news-section">
                            <h2>📰 最新市场消息</h2>
                            <div className="news-sentiment-summary" style={{
                                padding: '12px 16px',
                                background: result.news.overall_sentiment === 'positive'
                                    ? 'rgba(34, 197, 94, 0.1)'
                                    : result.news.overall_sentiment === 'negative'
                                        ? 'rgba(239, 68, 68, 0.1)'
                                        : 'rgba(107, 114, 128, 0.1)',
                                borderRadius: '8px',
                                marginBottom: '16px'
                            }}>
                                <span style={{ fontSize: '18px', marginRight: '8px' }}>
                                    {result.news.overall_sentiment === 'positive' ? '🟢' :
                                        result.news.overall_sentiment === 'negative' ? '🔴' : '⚪'}
                                </span>
                                <span>{result.news.sentiment_summary}</span>
                                <span style={{ marginLeft: '16px', fontSize: '12px', opacity: 0.7 }}>
                                    (正面 {result.news.positive_count} | 负面 {result.news.negative_count})
                                </span>
                            </div>
                            <div className="news-list">
                                {result.news.items.map((item, index) => (
                                    <div key={index} className="news-item" style={{
                                        padding: '12px 16px',
                                        background: 'var(--bg-tertiary)',
                                        borderRadius: '8px',
                                        marginBottom: '8px',
                                        borderLeft: `3px solid ${item.sentiment === 'positive' ? 'var(--success)' :
                                            item.sentiment === 'negative' ? 'var(--danger)' : 'var(--text-tertiary)'
                                            }`
                                    }}>
                                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                                            <h4 style={{ margin: 0, fontSize: '14px', fontWeight: '600' }}>
                                                <a href={item.url} target="_blank" rel="noopener noreferrer"
                                                    style={{ color: 'var(--text-primary)', textDecoration: 'none' }}>
                                                    {item.title}
                                                </a>
                                            </h4>
                                            <span style={{ fontSize: '12px', color: 'var(--text-tertiary)', whiteSpace: 'nowrap' }}>
                                                {item.source}
                                            </span>
                                        </div>
                                        <p style={{ margin: '8px 0 0', fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                                            {item.summary}
                                        </p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Company Overview */}
                    {result.company_overview && (
                        <div className="company-overview-card" style={{
                            background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(139, 92, 246, 0.05))',
                            border: '1px solid rgba(99, 102, 241, 0.2)',
                            borderRadius: '12px',
                            padding: '20px 24px',
                            marginBottom: '24px'
                        }}>
                            <h2 style={{
                                margin: '0 0 16px 0',
                                fontSize: '18px',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '8px'
                            }}>
                                🏢 公司概况
                            </h2>
                            <div style={{
                                lineHeight: 1.8,
                                color: 'var(--text-secondary)',
                                whiteSpace: 'pre-wrap'
                            }}>
                                {result.company_overview}
                            </div>
                        </div>
                    )}

                    {/* Five Pillars Analysis */}
                    <div className="pillars-section">
                        <h2>📋 五大支柱深度分析</h2>

                        {/* Accounting */}
                        <div className="pillar-card">
                            <div className="pillar-header" onClick={() => toggleSection('accounting')}>
                                <span>🏛️ 财务分析 (Accounting)</span>
                                <span className="toggle">{expandedSections.accounting ? '−' : '+'}</span>
                            </div>
                            {expandedSections.accounting && (
                                <div className="pillar-content">
                                    {result.pillars?.accounting}
                                </div>
                            )}
                        </div>

                        {/* Market */}
                        <div className="pillar-card">
                            <div className="pillar-header" onClick={() => toggleSection('market')}>
                                <span>🌍 市场分析 (Market)</span>
                                <span className="toggle">{expandedSections.market ? '−' : '+'}</span>
                            </div>
                            {expandedSections.market && (
                                <div className="pillar-content">
                                    {result.pillars?.market}
                                </div>
                            )}
                        </div>

                        {/* Investment */}
                        <div className="pillar-card">
                            <div className="pillar-header" onClick={() => toggleSection('investment')}>
                                <span>♟️ 投资分析 (Investment)</span>
                                <span className="toggle">{expandedSections.investment ? '−' : '+'}</span>
                            </div>
                            {expandedSections.investment && (
                                <div className="pillar-content">
                                    {result.pillars?.investment}
                                </div>
                            )}
                        </div>

                        {/* Regulatory */}
                        <div className="pillar-card">
                            <div className="pillar-header" onClick={() => toggleSection('regulatory')}>
                                <span>⚖️ 监管与治理 (Regulatory)</span>
                                <span className="toggle">{expandedSections.regulatory ? '−' : '+'}</span>
                            </div>
                            {expandedSections.regulatory && (
                                <div className="pillar-content">
                                    {result.pillars?.regulatory}
                                </div>
                            )}
                        </div>

                        {/* Ecosystem */}
                        <div className="pillar-card">
                            <div className="pillar-header" onClick={() => toggleSection('ecosystem')}>
                                <span>🕸️ 生态与周期 (Ecosystem)</span>
                                <span className="toggle">{expandedSections.ecosystem ? '−' : '+'}</span>
                            </div>
                            {expandedSections.ecosystem && (
                                <div className="pillar-content">
                                    {result.pillars?.ecosystem}
                                </div>
                            )}
                        </div>
                    </div>

                    {/* Pre-Mortem */}
                    <div className="pre-mortem-card">
                        <h3>📉 Pre-Mortem 反向思考</h3>
                        <p className="pre-mortem-subtitle">假设一年后投资亏损 50%，最可能的原因是什么？</p>
                        <div className="pre-mortem-content">
                            {result.verdict?.pre_mortem}
                        </div>
                    </div>

                    {/* Full Report */}
                    <div className="full-report-card">
                        <h3>📝 完整研报摘要</h3>
                        <div className="report-content">
                            {result.verdict?.full_report}
                        </div>
                    </div>

                    {/* Disclaimer */}
                    <div className="disclaimer">
                        {result.disclaimer}
                    </div>
                </div>
            )}
        </div>
    );
}

export default DeepAnalysis;
