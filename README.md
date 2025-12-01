# TitanFlow - Institutional Algorithmic Trading System

⚡ **TitanFlow** is an institutional-grade algorithmic trading system designed for high-frequency market operations with advanced risk management and capital preservation.

## 🏗️ Architecture

```
TitanFlow/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Dependencies
├── core/                  # Core system components
│   ├── session_manager.py # HFM login with stealth timings
│   └── vault.py          # Local credential encryption
├── connectors/           # Broker integrations
│   └── bridge.py         # Unified Binance/MT5 interface
├── database/             # Data management
│   └── lake.py           # DuckDB tick storage
├── brain/                # Trading strategies & optimization
│   ├── strategies.py     # WhaleHunter, VectorBreakout, LiquiditySweep
│   └── optimizer.py      # Hierarchical Risk Parity allocation
└── ui/                   # User interface
    ├── dashboard.py      # Dark-mode Plotly interface
    └── drawing.py        # Chart drawing tools
```

## 🚀 Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run TitanFlow**
   ```bash
   streamlit run app.py
   ```

3. **Configure Brokers**
   - Toggle strategies in the sidebar
   - Set risk parameters
   - Connect to Binance or HFM/MT5

## 🧠 Trading Strategies

### WhaleHunter
- Uses SmartMoneyConcepts for Order Block detection
- Identifies institutional liquidity zones
- Detects fair value gaps

### VectorBreakout  
- Uses Trendln for geometric resistance breaks
- Calculates support/resistance lines
- Detects breakout patterns

### LiquiditySweep
- Detects false breakouts and liquidity sweeps
- Volume-based confirmation
- Anti-manipulation signals

## 🛡️ Risk Management

- **Capital Preservation Priority**: Reduces lot size when volatility > threshold
- **Hierarchical Risk Parity**: Portfolio optimization using Riskfolio-Lib
- **Human Verification**: Pause system for captcha/manual intervention
- **Stealth Timings**: Randomized delays to avoid detection

## 🔧 Key Features

- **Dark Mode Interface** with Nunito font
- **Real-time Strategy Toggles** via sidebar
- **Encrypted Credential Storage** locally
- **High-speed Tick Storage** with DuckDB
- **Interactive Chart Drawing** tools
- **Multi-broker Support** (Binance API + MT5)

## ⚠️ Important Notes

- MT5 integration wrapped in try/except for Linux compatibility
- System prioritizes capital preservation over profits
- All credentials encrypted locally using Fernet
- Stealth timings implemented for HFM login sequences

---

**Built for institutional traders who demand precision, security, and performance.**