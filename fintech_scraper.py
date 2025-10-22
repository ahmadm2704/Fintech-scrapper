import yfinance as yf
import json
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

def save_dataset(dataset, filename_prefix):
    """
    Save structured data to CSV and full dataset to JSON.
    - dataset: Dictionary with 'structured' and 'unstructured' data
    - filename_prefix: Base name (e.g., 'AAPL_NASDAQ')
    """
    # Sanitize filename_prefix to replace invalid characters like '/'
    sanitized_prefix = filename_prefix.replace('/', '_').replace('\\', '_')
    
    # Construct file paths
    csv_file = f"{sanitized_prefix}_structured.csv"
    json_file = f"{sanitized_prefix}_full.json"
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(csv_file) or '.', exist_ok=True)
    
    # Save structured data to CSV
    df = pd.DataFrame(dataset['structured'])
    df.to_csv(csv_file, index=False)
    
    # Save full dataset to JSON (ensure keys are strings)
    with open(json_file, 'w', encoding='utf-8') as f:
        dataset['unstructured'] = {str(k): v for k, v in dataset['unstructured'].items()}
        json.dump(dataset, f, indent=4, ensure_ascii=False)

def scrape_financial_data(exchange, symbol, days=10):
    """
    This function gets data for a stock or crypto.
    - exchange: Like 'NASDAQ'
    - symbol: Like 'AAPL' or 'BTC-USD'
    - days: How many days of history (default 10)
    """
    try:
        # Fetch historical prices with buffer for indicators
        ticker = yf.Ticker(symbol)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days + 20)
        hist = ticker.history(start=start_date, end=end_date)
        
        if hist.empty:
            raise ValueError(f"No data for {symbol} on {exchange}")
        
        # Calculate structured indicators on full hist
        hist['Return'] = hist['Close'].pct_change()
        hist['Volatility'] = hist['Return'].rolling(window=5).std()
        hist['SMA_5'] = hist['Close'].rolling(window=5).mean()
        hist['SMA_10'] = hist['Close'].rolling(window=10).mean()
        
        # Drop NaNs after calculations
        hist = hist.dropna()
        
        # Take the last 'days' rows with valid data
        hist = hist.tail(days).copy()
        hist.index = hist.index.strftime('%Y-%m-%d')
        
        # Fetch news
        news = ticker.news
        news_data = {}
        for item in (news or [])[:20]:
            if 'content' in item and 'pubDate' in item['content']:
                pub_date_str = item['content']['pubDate']
                pub_date = datetime.strptime(pub_date_str, '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%d')
                if pub_date in hist.index:
                    if pub_date not in news_data:
                        news_data[pub_date] = []
                    news_data[pub_date].append({
                        'title': item['content']['title'],
                        'summary': item['content'].get('summary', '')
                    })
        
        # Initialize News column
        hist['News'] = 'No news'
        
        # Add news to data
        for date in hist.index:
            news_list = news_data.get(date, [])
            if news_list:
                combined = ' | '.join([f"{n['title']}: {n['summary']}" for n in news_list[:3]])
                hist.loc[date, 'News'] = combined
        
        # Prepare structured data
        structured = hist[['Open', 'High', 'Low', 'Close', 'Volume', 'Return', 'Volatility', 'SMA_5', 'SMA_10', 'News']].reset_index()
        structured.rename(columns={'index': 'Date'}, inplace=True)
        
        # Raw news for JSON
        unstructured = {date: news_data.get(date, []) for date in hist.index}
        
        # Full dataset
        dataset = {
            'structured': structured.to_dict('records'),
            'unstructured': unstructured,
            'metadata': {'exchange': exchange, 'symbol': symbol, 'fetched_on': end_date.strftime('%Y-%m-%d %H:%M:%S')}
        }
        
        return dataset
    
    except Exception as e:
        print(f"Error for {symbol}: {str(e)}", file=sys.stderr)
        return None

if __name__ == "__main__":
    # List of symbols and exchanges to scrape
    symbols_exchanges = [
        ('AAPL', 'NASDAQ'),
        ('MSFT', 'NASDAQ'),
        ('BTC-USD', 'N/A'),
        ('TSLA', 'NASDAQ'),
        ('NVDA', 'NASDAQ'),
        ('AMZN', 'NASDAQ'),
        ('META', 'NASDAQ'),
        ('GOOGL', 'NASDAQ'),
        ('JPM', 'NYSE'),
        ('XOM', 'NYSE'),
    ]
    
    for symbol, exchange in symbols_exchanges:
        print(f"Scraping {symbol} on {exchange}")
        dataset = scrape_financial_data(exchange, symbol)
        if dataset:
            save_dataset(dataset, f"{symbol}_{exchange}")
            print(f"Saved CSV: {symbol}_{exchange}_structured.csv")
            print(f"Saved JSON: {symbol}_{exchange}_full.json")
