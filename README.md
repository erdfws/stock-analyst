# 📈 股票智能分析助手 (Stock Analyst AI)

一个功能强大的本地化股票深度分析平台，结合了传统金融分析框架与 Google Gemini/Gemma AI 的强大能力，为投资者提供专业级的深度研报与决策支持。

[English](./README_EN.md) | 中文

## ✨ 核心亮点

### 🧠 独创 "五支柱" 用于深度分析
基于价值投资理念，系统从五个维度对个股进行全方位体检：
- **会计 (Accounting)**: 财务数据真实性与健康度分析
- **市场 (Market)**: 市场份额、竞争格局与行业地位
- **投资 (Investment)**: 资本配置效率与回报率
- **监管 (Regulatory)**: 政策风险与合规性评估
- **生态 (Ecosystem)**: 供应链、合作伙伴与商业生态

### 🤖 深度 AI 研报 (Deep Analysis)
一键生成媲美专业机构的深度研究报告，包含：
- **🔥 信念等级 (Conviction Level)**: 提供高/中/低信念评级及详细理由
- **💰 仓位管理建议**: 根据风险收益比建议最佳仓位、建仓策略及最大持仓上限
- **💎 内在价值估算**: 综合 DCF (现金流折现)、Graham 公式及历史 PE 估值，计算安全边际
- **🏆 质量因子评分**: 在盈利能力、稳定性、成长性、财务健康、分红能力五个维度打分
- **🎯 场景化分析**: 预测乐观、基准、悲观三种情景下的目标价与触发条件
- **🚪 科学退出策略**: 制定分批止盈点位、移动止损策略及时间止损规则
- **⚖️ 机会成本分析**: 对比无风险利率与大盘指数，评估持有性价比
- **🏦 机构动向**: 追踪北向资金流向与前十大股东持仓变化

## 🛠️ 功能特性

- **📊 市场全景驾驶舱**
  - 实时监控 A股/港股/美股核心指数
  - 资金流向热力图（北向/主力/散户）
  - 热门板块领涨领跌实时看板

- **💡 智能交易决策**
  - 自动识别技术形态（如"双底"、"头肩顶"等）
  - 阻力位与支撑位自动测算
  - 结合 RSI/MACD/KDJ 等指标的量化评分

- **🌡️ 市场情绪温度计**
  - 贪婪/恐惧指数实时计算
  - VIX 波动率分析与择时建议

- **📅 催化剂日历**
  - 追踪可能影响股价的重大事件（财报、产品发布、政策会议等）

## 🏗️ 技术架构

- **前端**: React 18 + Vite + Recharts (高性能图表库)
- **后端**: Python FastAPI (异步高性能)
- **数据源**: AkShare (开源金融数据接口)
- **AI 引擎**: Google Gemini Pro / Flash 或 Gemma (需配置 API Key)

## 🚀 快速开始

### 1. 环境准备
确保已安装 Python 3.9+ 和 Node.js 16+。

### 2. 安装后端依赖
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 安装前端依赖
```bash
cd frontend
npm install
```

### 4. 启动应用

**方式一：一键启动 (MacOS/Linux)**
```bash
chmod +x start.sh
./start.sh
```

**方式二：手动分步启动**

终端 1 - 启动后端 API:
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

终端 2 - 启动前端界面:
```bash
cd frontend
npm run dev
```

### 5. 访问与配置
1.  浏览器访问: `http://localhost:5173`
2.  点击左侧侧边栏 **⚙️ 设置**
3.  填入您的 [Google AI API Key](https://aistudio.google.com/apikey)
4.  选择模型（建议 `gemini-2.0-flash` 以获得最快响应速度）

## 📂 项目结构

```
stock-analyst/
├── backend/           # Python FastAPI 后端
│   ├── app/
│   │   ├── routers/   # 核心业务路由 (stock.py, analysis.py)
│   │   ├── services/  # 数据与计算服务 (data_service.py)
│   │   └── models/    # Pydantic 数据模型
│   └── requirements.txt
├── frontend/          # React 前端工程
│   ├── src/
│   │   ├── pages/     # 页面组件 (DeepAnalysis.jsx, Dashboard.jsx)
│   │   ├── components/# 通用 UI 组件
│   │   └── services/  # Axios API 请求封装
└── README.md
```

## ⚠️ 免责声明

本项目仅供计算机编程学习与金融数据分析研究使用。
- **不构成投资建议**: 项目生成的任何报告、评级或价格预测均由 AI 基于公开数据计算得出，仅供参考。
- **风险自负**: 股市有风险，投资需谨慎。开发者不对因使用本软件造成的任何资金损失负责。

## 📄 License
MIT License
