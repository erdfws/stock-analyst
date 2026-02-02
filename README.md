# 股票智能分析助手

一个本地运行的股票分析 Web 应用，提供市场分析、买卖建议和 AI 智能分析功能。

## 功能特性

- 📊 **市场概览** - 实时显示 A股/港股/美股指数、资金流向、热门板块
- 💡 **智能买卖建议** - 基于 5 支柱分析框架的个股分析
- 🤖 **AI 分析** - 集成 Gemini/Gemma API 进行智能分析
- 📈 **技术指标** - MA/MACD/RSI/KDJ 等指标自动计算

## 技术栈

- **前端**: React + Vite
- **后端**: Python + FastAPI
- **数据源**: AkShare (免费)
- **AI**: Google Gemini / Gemma API

## 快速开始

### 1. 安装后端依赖

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 安装前端依赖

```bash
cd frontend
npm install
```

### 3. 启动应用

**方式一：使用启动脚本**

```bash
chmod +x start.sh
./start.sh
```

**方式二：手动启动**

终端 1 - 启动后端:
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

终端 2 - 启动前端:
```bash
cd frontend
npm run dev
```

### 4. 访问应用

打开浏览器访问: http://localhost:5173

### 5. 配置 API Key

1. 点击左侧 ⚙️ 设置
2. 输入您的 [Google AI API Key](https://aistudio.google.com/apikey)
3. 选择模型（推荐 gemini-2.0-flash）
4. 保存设置

## 使用说明

### 首页 - 市场概览

- 查看 A股/港股/美股主要指数
- 查看资金流向（北向资金、主力/散户净流入）
- 查看热门板块
- AI 生成的市场综合分析

### 买卖建议

1. 输入股票代码（如 600519、00700、AAPL）
2. 点击分析
3. 查看：
   - 技术指标（MA/MACD/RSI/KDJ）
   - 资金流向
   - 5 支柱分析（Accounting/Market/Investment/Regulatory/Ecosystem）
   - Final Verdict（评级、目标价、止损位）

## 支持的市场

| 市场 | 代码格式 | 示例 |
|------|---------|------|
| A 股 | 6位数字 | 600519（茅台） |
| 港股 | 5位数字 | 00700（腾讯） |
| 美股 | 字母代码 | AAPL（苹果） |

## 项目结构

```
stock-analyst/
├── backend/           # Python 后端
│   ├── app/
│   │   ├── main.py          # FastAPI 入口
│   │   ├── routers/         # API 路由
│   │   └── services/        # 业务逻辑
│   └── requirements.txt
├── frontend/          # React 前端
│   ├── src/
│   │   ├── pages/           # 页面组件
│   │   └── services/        # API 调用
│   └── package.json
├── SKILL.md           # Stock Skill 定义
└── README.md
```

## 免责声明

本应用仅供学习和研究使用，不构成任何投资建议。投资有风险，入市需谨慎。
