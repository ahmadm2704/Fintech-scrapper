# Supabase Setup Guide for FinTech Forecaster

This guide will help you set up Supabase as the database backend for the FinTech Forecaster application.

## 🚀 Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Environment Configuration
Your `.env` file should contain:
```env
SUPABASE_URL=https://oxtatwunohudmfaghrroo.supabase.co
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im94dGF0d3Vub2h1ZG1mYWdocm9vIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk3Njg3MjYsImV4cCI6MjA3NTM0NDcyNn0.FhPZ0lSjOrmYuC7uL2yFoADw800jphOH7o7NfSDqylQ
DATABASE_TYPE=supabase
```

### 3. Database Schema Setup
Run the setup script to create the required database schema:
```bash
python setup_supabase.py
```

### 4. Start the Application
```bash
python start.py
```

## 📊 Database Schema

The application uses the following tables:

### `historical_data`
- Stores OHLCV data and technical indicators
- Fields: symbol, date, open, high, low, close, volume, return, volatility, sma_5, sma_10, sma_20, rsi, macd

### `news`
- Stores news articles and sentiment data
- Fields: symbol, date, headline, summary, url, source, sentiment

### `forecasts`
- Stores model predictions and metrics
- Fields: symbol, model_name, horizon, timestamp, predicted_values, metrics, additional_data

### `metadata`
- Stores symbol metadata and configuration
- Fields: symbol, last_updated, data

## 🔧 Manual Setup (Alternative)

If the automated setup doesn't work, you can manually set up the database:

### 1. Access Supabase Dashboard
1. Go to [supabase.com](https://supabase.com)
2. Sign in to your account
3. Open your project dashboard

### 2. Create Tables
1. Go to the SQL Editor
2. Copy and paste the contents of `supabase_schema.sql`
3. Execute the SQL script

### 3. Configure Row Level Security (RLS)
The schema includes RLS policies that allow:
- Anonymous read access to all tables
- Authenticated user full access to all tables

### 4. Test the Setup
```bash
python -c "
from backend.supabase_client import get_database
db = get_database()
print('Available symbols:', db.get_available_symbols())
print('Database stats:', db.get_database_stats())
"
```

## 🚀 Usage Examples

### CLI Usage
```bash
# Scrape data for Apple stock
python main.py scrape --symbol AAPL --days 60

# Train an LSTM model
python main.py train --symbol AAPL --model lstm --days 60

# Make predictions
python main.py predict --symbol AAPL --model lstm --horizon 30

# Run backtest
python main.py backtest --symbol AAPL --model lstm --strategy momentum

# Compare models
python main.py compare --symbol AAPL --models arima lstm gru
```

### Web Dashboard
```bash
# Start the web server
python main.py server

# Open http://localhost:5000 in your browser
```

### Programmatic Usage
```python
from backend.supabase_client import get_database
from scraper.scrape_live_data import FinTechScraper

# Initialize database
db = get_database()

# Initialize scraper
scraper = FinTechScraper(db)

# Scrape data
data = scraper.scrape_symbol('AAPL', days=60)

# Fetch historical data
hist_data = db.fetch_history('AAPL', days=60)

# Save forecast
db.save_forecast('AAPL', 'lstm', 30, [150.0, 151.0, 152.0], {'rmse': 0.5})
```

## 🔍 Monitoring and Maintenance

### Database Statistics
```python
from backend.supabase_client import get_database

db = get_database()
stats = db.get_database_stats()
print(f"Historical data records: {stats['historical_data_count']}")
print(f"News articles: {stats['news_count']}")
print(f"Forecasts: {stats['forecasts_count']}")
print(f"Symbols: {stats['symbols_count']}")
```

### Clean Old Data
```python
# Clean data older than 365 days
db.delete_old_data('AAPL', days_to_keep=365)
```

### Health Check
```bash
# Check database connectivity
python -c "
from backend.supabase_client import get_database
try:
    db = get_database()
    stats = db.get_database_stats()
    print('✓ Database connection successful')
    print(f'Stats: {stats}')
except Exception as e:
    print(f'✗ Database connection failed: {e}')
"
```

## 🛠️ Troubleshooting

### Common Issues

1. **Connection Failed**
   - Check your Supabase URL and key in `.env`
   - Ensure your Supabase project is active
   - Verify network connectivity

2. **Table Not Found**
   - Run `python setup_supabase.py` to create tables
   - Check if the SQL schema was executed successfully

3. **Permission Denied**
   - Verify RLS policies are set correctly
   - Check if your API key has the right permissions

4. **Data Not Saving**
   - Check if the table schema matches the data structure
   - Verify that required fields are not null

### Debug Mode
Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Test Connection
```python
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()
url = os.getenv('SUPABASE_URL')
key = os.getenv('SUPABASE_ANON_KEY')

client = create_client(url, key)
result = client.table('historical_data').select('*').limit(1).execute()
print(f"Connection test: {len(result.data)} records found")
```

## 📈 Performance Optimization

### Indexing
The schema includes optimized indexes for:
- Symbol and date lookups
- Time-based queries
- Model performance queries

### Query Optimization
- Use specific date ranges when fetching data
- Limit the number of records returned
- Use pagination for large datasets

### Caching
Consider implementing caching for:
- Frequently accessed symbol lists
- Model predictions
- Historical data summaries

## 🔒 Security Considerations

### API Key Security
- Never commit your `.env` file to version control
- Use environment variables in production
- Rotate your API keys regularly

### Data Privacy
- The application stores financial data
- Ensure compliance with data protection regulations
- Consider data retention policies

### Access Control
- Use Supabase's built-in authentication for production
- Implement proper user roles and permissions
- Monitor API usage and access patterns

## 🚀 Production Deployment

### Environment Variables
```env
SUPABASE_URL=your_production_url
SUPABASE_ANON_KEY=your_production_key
DATABASE_TYPE=supabase
FLASK_ENV=production
SECRET_KEY=your_secret_key
```

### Database Configuration
- Use connection pooling for high-traffic applications
- Set up monitoring and alerting
- Implement backup and recovery procedures

### Scaling Considerations
- Monitor database performance
- Consider read replicas for heavy read workloads
- Implement proper error handling and retry logic

---

**Need Help?** Check the logs in `fintech_forecaster.log` or create an issue in the repository.





