import { useState, useEffect } from 'react';
import { api } from '../services/api';

function Settings() {
    const [apiKey, setApiKey] = useState('');
    const [tavilyApiKey, setTavilyApiKey] = useState('');
    const [selectedModel, setSelectedModel] = useState('gemini-2.0-flash');
    const [refreshInterval, setRefreshInterval] = useState(5);
    const [proxyUrl, setProxyUrl] = useState('');
    const [apiKeySet, setApiKeySet] = useState(false);
    const [tavilyApiKeySet, setTavilyApiKeySet] = useState(false);
    const [availableModels, setAvailableModels] = useState([]);
    const [customModel, setCustomModel] = useState('');

    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [validating, setValidating] = useState(false);
    const [message, setMessage] = useState(null);

    const defaultModels = [
        { name: 'gemini-3-flash-preview', label: 'Gemini 3 Flash Preview (最新)', category: 'Gemini' },
        { name: 'gemini-3-pro-preview', label: 'Gemini 3 Pro Preview', category: 'Gemini' },
        { name: 'gemini-2.5-flash', label: 'Gemini 2.5 Flash', category: 'Gemini' },
        { name: 'gemini-2.5-pro', label: 'Gemini 2.5 Pro', category: 'Gemini' },
        { name: 'gemini-2.0-flash', label: 'Gemini 2.0 Flash (推荐)', category: 'Gemini' },
        { name: 'gemini-2.0-flash-lite', label: 'Gemini 2.0 Flash Lite', category: 'Gemini' },
        { name: 'gemini-1.5-flash', label: 'Gemini 1.5 Flash', category: 'Gemini' },
        { name: 'gemini-1.5-pro', label: 'Gemini 1.5 Pro', category: 'Gemini' },
    ];

    useEffect(() => {
        loadSettings();
    }, []);

    const loadSettings = async () => {
        setLoading(true);
        try {
            const data = await api.getSettings();
            setApiKeySet(data.google_api_key_set);
            setTavilyApiKeySet(data.tavily_api_key_set || false);
            setSelectedModel(data.selected_model || 'gemini-2.0-flash');
            setRefreshInterval(data.refresh_interval || 5);
            setProxyUrl(data.proxy_url || '');
            setAvailableModels(data.available_models || []);
        } catch (err) {
            setMessage({ type: 'error', text: '加载设置失败: ' + err.message });
        } finally {
            setLoading(false);
        }
    };

    const handleValidateKey = async () => {
        if (!apiKey.trim()) {
            setMessage({ type: 'error', text: '请输入 API Key' });
            return;
        }

        setValidating(true);
        try {
            const result = await api.validateApiKey(apiKey.trim());
            if (result.valid) {
                setMessage({ type: 'success', text: result.message });
                if (result.available_models) {
                    setAvailableModels(result.available_models);
                }
            } else {
                setMessage({ type: 'error', text: result.message });
            }
        } catch (err) {
            setMessage({ type: 'error', text: '验证失败: ' + err.message });
        } finally {
            setValidating(false);
        }
    };

    const handleSave = async () => {
        setSaving(true);
        setMessage(null);

        try {
            const settings = {
                selected_model: customModel.trim() || selectedModel,
                refresh_interval: refreshInterval,
                proxy_url: proxyUrl.trim()
            };

            if (apiKey.trim()) {
                settings.google_api_key = apiKey.trim();
            }
            if (tavilyApiKey.trim()) {
                settings.tavily_api_key = tavilyApiKey.trim();
            }

            await api.updateSettings(settings);
            setMessage({ type: 'success', text: '设置已保存' });
            setApiKey(''); // Clear the input after saving
            setTavilyApiKey(''); // Clear Tavily key input
            loadSettings(); // Reload to get updated state
        } catch (err) {
            setMessage({ type: 'error', text: '保存失败: ' + err.message });
        } finally {
            setSaving(false);
        }
    };

    if (loading) {
        return (
            <div className="loading">
                <div className="loading-spinner"></div>
                <span style={{ marginLeft: '12px' }}>加载设置...</span>
            </div>
        );
    }

    const geminiModels = defaultModels.filter(m => m.category === 'Gemini');
    const gemmaModels = defaultModels.filter(m => m.category === 'Gemma');

    return (
        <div>
            <div className="page-header">
                <h1 className="page-title">⚙️ 设置</h1>
            </div>

            {/* Message */}
            {message && (
                <div className={`message ${message.type}`}>
                    {message.type === 'success' ? '✅' : '⚠️'} {message.text}
                </div>
            )}

            {/* AI Configuration */}
            <div className="settings-section">
                <h2 className="settings-title">🤖 AI 模型配置</h2>

                <div className="form-group">
                    <label className="form-label">
                        Google AI API Key
                        {apiKeySet && <span style={{ color: 'var(--success)', marginLeft: '8px' }}>✓ 已配置</span>}
                    </label>
                    <div className="input-group">
                        <input
                            type="password"
                            className="input"
                            placeholder={apiKeySet ? '已设置，输入新值以更新' : '输入您的 Google AI API Key'}
                            value={apiKey}
                            onChange={(e) => setApiKey(e.target.value)}
                        />
                        <button
                            className="btn btn-secondary"
                            onClick={handleValidateKey}
                            disabled={validating || !apiKey.trim()}
                        >
                            {validating ? '验证中...' : '验证'}
                        </button>
                    </div>
                    <small style={{ color: 'var(--text-muted)', marginTop: '8px', display: 'block' }}>
                        获取 API Key: <a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener noreferrer" style={{ color: 'var(--accent-primary)' }}>Google AI Studio</a>
                    </small>
                </div>

                <div className="form-group">
                    <label className="form-label">
                        📰 Tavily API Key（新闻搜索，可选）
                        {tavilyApiKeySet && <span style={{ color: 'var(--success)', marginLeft: '8px' }}>✓ 已配置</span>}
                    </label>
                    <input
                        type="password"
                        className="input"
                        placeholder={tavilyApiKeySet ? '已设置，输入新值以更新' : '输入 Tavily API Key 以启用新闻搜索'}
                        value={tavilyApiKey}
                        onChange={(e) => setTavilyApiKey(e.target.value)}
                    />
                    <small style={{ color: 'var(--text-muted)', marginTop: '8px', display: 'block' }}>
                        获取免费 API Key (1000次/月): <a href="https://tavily.com" target="_blank" rel="noopener noreferrer" style={{ color: 'var(--accent-primary)' }}>Tavily.com</a>
                        <span style={{ marginLeft: '8px' }}>• 启用后深度分析将包含最新市场消息</span>
                    </small>
                </div>

                <div className="form-group">
                    <label className="form-label">
                        🌐 代理设置 (Gemini API)
                    </label>
                    <input
                        type="text"
                        className="input"
                        placeholder="例如: http://127.0.0.1:7890 (留空则不使用代理)"
                        value={proxyUrl}
                        onChange={(e) => setProxyUrl(e.target.value)}
                    />
                    <small style={{ color: 'var(--text-muted)', marginTop: '8px', display: 'block' }}>
                        Gemini API 会使用此代理访问，AkShare 会自动直连国内数据源
                    </small>
                </div>

                <div className="form-group">
                    <label className="form-label">选择模型</label>

                    <div style={{ marginBottom: '16px' }}>
                        <div style={{ color: 'var(--text-secondary)', fontSize: '14px', marginBottom: '8px' }}>
                            📦 Gemini 系列
                        </div>
                        <div className="model-options">
                            {geminiModels.map((model) => (
                                <label key={model.name} className={`model-option ${selectedModel === model.name ? 'selected' : ''}`}>
                                    <input
                                        type="radio"
                                        name="model"
                                        value={model.name}
                                        checked={selectedModel === model.name}
                                        onChange={(e) => {
                                            setSelectedModel(e.target.value);
                                            setCustomModel('');
                                        }}
                                    />
                                    <span>{model.label}</span>
                                </label>
                            ))}
                        </div>
                    </div>


                    <div>
                        <div style={{ color: 'var(--text-secondary)', fontSize: '14px', marginBottom: '8px' }}>
                            ✏️ 自定义模型名称
                        </div>
                        <input
                            type="text"
                            className="input"
                            placeholder="输入其他模型名称，如 gemini-4.0-flash"
                            value={customModel}
                            onChange={(e) => setCustomModel(e.target.value)}
                            style={{ maxWidth: '400px' }}
                        />
                    </div>
                </div>
            </div>

            {/* Data Settings */}
            <div className="settings-section">
                <h2 className="settings-title">📊 数据设置</h2>

                <div className="form-group">
                    <label className="form-label">数据刷新间隔（分钟）</label>
                    <select
                        className="select"
                        value={refreshInterval}
                        onChange={(e) => setRefreshInterval(parseInt(e.target.value))}
                        style={{ maxWidth: '200px' }}
                    >
                        <option value={1}>1 分钟</option>
                        <option value={5}>5 分钟</option>
                        <option value={10}>10 分钟</option>
                        <option value={30}>30 分钟</option>
                        <option value={60}>60 分钟</option>
                    </select>
                </div>
            </div>

            {/* Save Button */}
            <button
                className="btn btn-primary"
                onClick={handleSave}
                disabled={saving}
                style={{ marginTop: '16px' }}
            >
                {saving ? '保存中...' : '💾 保存设置'}
            </button>
        </div>
    );
}

export default Settings;
