# FinTech Forecaster - AI-Powered Financial Predictions

A comprehensive financial forecasting system that combines traditional time series models with advanced neural networks to predict stock prices and cryptocurrency values. Built with Python, PyTorch, and modern web technologies.

## 🚀 Features

### 📊 Data Collection & Processing
- **Real-time Data Scraping**: Fetches OHLCV data using yfinance
- **News Integration**: Scrapes latest headlines from Yahoo Finance and CoinDesk
- **Technical Indicators**: Calculates RSI, MACD, Moving Averages, and more
- **MongoDB Storage**: Efficient data storage with proper indexing

### 🤖 Machine Learning Models
- **Traditional Models**: ARIMA, VAR, Moving Average, Exponential Smoothing
- **Neural Networks**: LSTM, GRU, Transformer models with GPU acceleration
- **Model Validation**: Walk-forward validation and cross-validation
- **Performance Metrics**: RMSE, MAE, MAPE, R², Sharpe Ratio

### 📈 Backtesting & Analysis
- **Walk-forward Backtesting**: Realistic performance simulation
- **Trading Strategies**: Buy & Hold, Momentum, Mean Reversion, Threshold-based
- **Risk Metrics**: Maximum Drawdown, Volatility, Sharpe Ratio
- **Strategy Comparison**: Side-by-side performance analysis

### 🖥️ Web Dashboard
- **Modern UI**: Dark theme with Bootstrap 5 and Plotly visualizations
- **Interactive Charts**: Candlestick charts with forecast overlays
- **Real-time Updates**: Live data refresh and model retraining
- **Model Comparison**: Visual comparison of different models

### 🔧 CLI & Automation
- **Command Line Interface**: Full CLI for all operations
- **Scheduled Jobs**: Automated daily data updates and model retraining
- **Health Monitoring**: System health checks and error reporting

## 📁 Project Structure

```
FinTech_Assignment/
├── scraper/                 # Data scraping modules
│   └── scrape_live_data.py  # Enhanced scraper with news integration
├── backend/                 # Backend services
│   ├── database.py          # MongoDB database layer
│   └── api.py              # Flask REST API
├── models/                  # Machine learning models
│   ├── base_model.py       # Abstract base model class
│   ├── traditional_models.py # ARIMA, VAR, Moving Average models
│   ├── neural_models.py    # LSTM, GRU, Transformer models
│   ├── validation.py       # Model validation framework
│   └── backtest.py         # Backtesting module
├── viz/                     # Visualization modules
│   └── plotting.py         # Plotly visualization functions
├── templates/               # Web templates
│   └── dashboard.html      # Main dashboard
├── static/                  # Static web assets
├── data/                    # Data storage directory
├── models/                  # Saved model files
├── outputs/                 # Output files
├── main.py                  # Main CLI application
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Supabase account (recommended) or MongoDB 4.4+
- CUDA (optional, for GPU acceleration)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd FinTech_Assignment
   ```

2. **Create virtual environment**
   ```bash
   python -m venv myenv
   source myenv/bin/activate  # On Windows: myenv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up Supabase (Recommended)**
   ```bash
   # Copy your Supabase credentials to .env file
   # Then run the setup script
   python setup_supabase.py
   ```
   
   **OR** **Start MongoDB (Alternative)**
   ```bash
   # On Windows
   mongod
   
   # On macOS with Homebrew
   brew services start mongodb-community
   
   # On Ubuntu
   sudo systemctl start mongod
   ```

5. **Initialize the database**
   ```bash
   python main.py scrape --symbol AAPL --days 60
   ```

## 🚀 Quick Start

### Database Options

The application supports two database backends:

1. **Supabase (Recommended)**: Cloud-hosted PostgreSQL with real-time features
2. **MongoDB**: Local or cloud-hosted NoSQL database

To switch between databases, set the `DATABASE_TYPE` environment variable:
```bash
# Use Supabase (default)
export DATABASE_TYPE=supabase

# Use MongoDB
export DATABASE_TYPE=mongodb
```

### Web Dashboard
```bash
python main.py server
```
Open http://localhost:5000 in your browser.

### CLI Usage

**Scrape data for a symbol:**
```bash
python main.py scrape --symbol AAPL --days 60
```

**Train a model:**
```bash
python main.py train --symbol AAPL --model lstm --days 60
```

**Make predictions:**
```bash
python main.py predict --symbol AAPL --model lstm --horizon 30
```

**Run backtest:**
```bash
python main.py backtest --symbol AAPL --model lstm --strategy momentum
```

**Compare models:**
```bash
python main.py compare --symbol AAPL --models arima lstm gru
```

**Start scheduler:**
```bash
python main.py scheduler --action start
```

## 📊 API Endpoints

### Data Endpoints
- `GET /api/symbols` - Get available symbols
- `GET /api/history?symbol=AAPL&days=60` - Get historical data
- `GET /api/news?symbol=AAPL&days=30` - Get news data
- `POST /api/scrape` - Scrape fresh data

### Model Endpoints
- `POST /api/predict` - Make predictions
- `GET /api/metrics?symbol=AAPL` - Get model metrics
- `POST /api/backtest` - Run backtest
- `POST /api/compare` - Compare models
- `POST /api/strategies` - Compare trading strategies

## 🧠 Model Details

### Traditional Models
- **ARIMA**: AutoRegressive Integrated Moving Average
- **VAR**: Vector Autoregression for multivariate time series
- **Moving Average**: Simple baseline model
- **Exponential Smoothing**: Holt-Winters method

### Neural Models
- **LSTM**: Long Short-Term Memory networks
- **GRU**: Gated Recurrent Units
- **Transformer**: Attention-based architecture

### Features
- GPU acceleration with CUDA
- Early stopping and regularization
- Batch normalization and dropout
- Mixed precision training

## 📈 Backtesting Strategies

1. **Buy & Hold**: Simple buy and hold strategy
2. **Momentum**: Trade based on price momentum
3. **Mean Reversion**: Trade based on price reversals
4. **Threshold**: Trade based on prediction thresholds

## 🎯 Performance Metrics

- **RMSE**: Root Mean Square Error
- **MAE**: Mean Absolute Error
- **MAPE**: Mean Absolute Percentage Error
- **R²**: Coefficient of Determination
- **Sharpe Ratio**: Risk-adjusted returns
- **Maximum Drawdown**: Largest peak-to-trough decline

## 🔧 Configuration

### Environment Variables
```bash
export MONGODB_URI="mongodb://localhost:27017/"
export FLASK_ENV="development"
export CUDA_VISIBLE_DEVICES="0"  # For GPU selection
```

### Model Parameters
Models can be configured through the CLI or API:
- Sequence length for neural models
- Hidden layer sizes
- Learning rates
- Dropout rates
- Number of epochs

## 📊 Dashboard Features

### Interactive Charts
- Candlestick charts with forecast overlays
- Technical indicator overlays
- Zoom and pan functionality
- Real-time data updates

### Model Comparison
- Side-by-side performance metrics
- Visual comparison charts
- Statistical significance testing
- Model ranking

### News Integration
- Latest news headlines
- Sentiment analysis (future feature)
- News impact on predictions
- Source attribution

## 🚀 Advanced Usage

### Custom Models
```python
from models.base_model import BaseModel

class CustomModel(BaseModel):
    def train(self, series):
        # Custom training logic
        pass
    
    def predict(self, horizon):
        # Custom prediction logic
        pass
```

### Custom Strategies
```python
from models.backtest import Backtester

def custom_strategy(actual_price, predicted_price, recent_prices):
    # Custom trading logic
    return signal  # -1, 0, or 1
```

### Batch Processing
```python
symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA']
for symbol in symbols:
    result = app.predict(symbol, 'lstm', horizon=30)
    print(f"{symbol}: {result['metrics']}")
```

## 🔍 Monitoring & Logging

### Log Files
- `fintech_forecaster.log`: Main application log
- `scraper.log`: Data scraping log
- `models/`: Saved model files

### Health Checks
- Database connectivity
- Model performance monitoring
- Data freshness checks
- Error rate tracking

## 🛡️ Error Handling

- Graceful degradation on API failures
- Automatic retry mechanisms
- Comprehensive error logging
- User-friendly error messages

## 🔮 Future Enhancements

- [ ] Sentiment analysis integration
- [ ] Real-time streaming data
- [ ] Advanced portfolio optimization
- [ ] Multi-asset correlation analysis
- [ ] Cloud deployment support
- [ ] Mobile app interface

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

**Tehreem Nisar** - CS4063 NLP

## 🙏 Acknowledgments

- yfinance for financial data
- PyTorch for deep learning
- Plotly for visualizations
- MongoDB for data storage
- Bootstrap for UI components

---

**Built with ❤️ for the future of financial forecasting**
