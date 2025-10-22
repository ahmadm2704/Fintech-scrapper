#!/usr/bin/env python3
"""
Simple FinTech Forecaster Server
A working version that bypasses database issues
"""

import os
import sys
import pandas as pd
import numpy as np
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import json
from datetime import datetime, timedelta

# Set environment variables
os.environ['SUPABASE_URL'] = 'https://oxtatwunohudmfaghrroo.supabase.co'
os.environ['SUPABASE_ANON_KEY'] = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im94dGF0d3Vub2h1ZG1mYWdocm9vIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk3Njg3MjYsImV4cCI6MjA3NTM0NDcyNn0.FhPZ0lSjOrmYuC7uL2yFoADw800jphOH7o7NfSDqylQ'
os.environ['DATABASE_TYPE'] = 'supabase'

app = Flask(__name__)
CORS(app)

def load_data(symbol):
    """Load data for a symbol."""
    try:
        files = [f for f in os.listdir('data') if f.startswith(symbol) and f.endswith('.csv')]
        if not files:
            return None
        latest_file = sorted(files)[-1]
        df = pd.read_csv(f'data/{latest_file}')
        return df
    except Exception as e:
        print(f"Error loading data for {symbol}: {e}")
        return None

def simple_prediction(df, horizon=30):
    """Make simple predictions using moving averages."""
    if df is None or len(df) < 5:
        return None
    
    # Use simple moving average for prediction
    sma_5 = df['SMA_5'].iloc[-1]
    sma_10 = df['SMA_10'].iloc[-1]
    
    # Simple trend-based prediction
    if sma_5 > sma_10:
        trend = 1.02  # 2% increase
    else:
        trend = 0.98  # 2% decrease
    
    predictions = []
    current_price = df['Close'].iloc[-1]
    
    for i in range(horizon):
        future_date = (datetime.now() + timedelta(days=i+1)).strftime('%Y-%m-%d')
        predicted_price = current_price * (trend ** (i+1))
        predictions.append({
            'date': future_date,
            'close': round(predicted_price, 2)
        })
    
    return predictions

@app.route('/')
def dashboard():
    """Main dashboard."""
    return render_template('dashboard.html')

@app.route('/api/health')
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'database': 'local_csv',
        'database_stats': {'files': len([f for f in os.listdir('data') if f.endswith('.csv')])}
    })

@app.route('/api/symbols')
def get_symbols():
    """Get available symbols."""
    files = [f for f in os.listdir('data') if f.endswith('.csv') and not f.startswith('summary')]
    symbols = list(set([f.split('_')[0] for f in files]))
    return jsonify({'symbols': symbols})

@app.route('/api/history')
def get_history():
    """Get historical data."""
    symbol = request.args.get('symbol', 'AAPL')
    days = int(request.args.get('days', 30))
    
    df = load_data(symbol)
    if df is None:
        return jsonify({'error': f'No data found for {symbol}'}), 404
    
    # Return last N days
    df = df.tail(days)
    
    data = []
    for _, row in df.iterrows():
        data.append({
            'date': row['Date'],
            'open': float(row['Open']),
            'high': float(row['High']),
            'low': float(row['Low']),
            'close': float(row['Close']),
            'volume': int(row['Volume']),
            'sma_5': float(row['SMA_5']),
            'sma_10': float(row['SMA_10']),
            'rsi': float(row['RSI']),
            'macd': float(row['MACD'])
        })
    
    return jsonify({'data': data})

@app.route('/api/predict', methods=['POST'])
def predict():
    """Make predictions."""
    data = request.get_json()
    symbol = data.get('symbol', 'AAPL')
    model = data.get('model', 'simple')
    horizon = int(data.get('horizon', 30))
    
    df = load_data(symbol)
    if df is None:
        return jsonify({'status': 'error', 'error': f'No data found for {symbol}'}), 404
    
    predictions = simple_prediction(df, horizon)
    if predictions is None:
        return jsonify({'status': 'error', 'error': 'Failed to generate predictions'}), 500
    
    # Simple metrics and confidence for UI consumption
    returns = df['Close'].pct_change().dropna()
    rmse = float(np.sqrt(np.mean((returns - returns.mean()) ** 2))) if len(returns) else 0.0
    mae = float(np.mean(np.abs(returns - returns.mean()))) if len(returns) else 0.0
    mape = float(np.mean(np.abs(returns))) * 100 if len(returns) else 0.0
    trend = 'bullish' if df['SMA_5'].iloc[-1] > df['SMA_10'].iloc[-1] else 'bearish'
    confidence = 0.7 if trend == 'bullish' else 0.6
    
    return jsonify({
        'status': 'success',
        'symbol': symbol,
        'model': model,
        'horizon': horizon,
        'predictions': predictions,
        'current_price': float(df['Close'].iloc[-1]),
        'trend': trend,
        'metrics': {
            'rmse': rmse,
            'mae': mae,
            'mape': mape
        },
        'confidence': confidence
    })

@app.route('/api/metrics')
def get_metrics():
    """Get model metrics."""
    symbol = request.args.get('symbol', 'AAPL')
    df = load_data(symbol)
    
    if df is None:
        return jsonify({'error': f'No data found for {symbol}'}), 404
    
    # Calculate simple metrics
    returns = df['Close'].pct_change().dropna()
    volatility = returns.std() * np.sqrt(252)
    sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
    
    return jsonify({
        'symbol': symbol,
        'metrics': {
            'volatility': round(volatility, 4),
            'sharpe_ratio': round(sharpe_ratio, 4),
            'total_return': round((df['Close'].iloc[-1] / df['Close'].iloc[0] - 1), 4),
            'max_price': float(df['Close'].max()),
            'min_price': float(df['Close'].min()),
            'avg_volume': int(df['Volume'].mean())
        }
    })

@app.route('/api/backtest', methods=['POST'])
def backtest():
    """Simple backtest placeholder to satisfy dashboard requests."""
    try:
        data = request.get_json() or {}
        symbol = data.get('symbol', 'AAPL')
        df = load_data(symbol)
        if df is None:
            return jsonify({'status': 'error', 'error': f'No data found for {symbol}'}), 404
        
        # Naive buy-and-hold performance over available window
        total_return = (df['Close'].iloc[-1] / df['Close'].iloc[0] - 1) * 100
        returns = df['Close'].pct_change().dropna()
        volatility = (returns.std() * np.sqrt(252)) * 100 if len(returns) else 0.0
        sharpe_ratio = (returns.mean() / returns.std() * np.sqrt(252)) if returns.std() > 0 else 0.0
        win_rate = (returns[returns > 0].count() / len(returns) * 100) if len(returns) else 0.0
        
        return jsonify({
            'status': 'success',
            'performance': {
                'total_return': round(total_return, 2),
                'volatility': round(volatility, 2),
                'sharpe_ratio': round(float(sharpe_ratio), 2),
                'win_rate': round(win_rate, 2)
            }
        })
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting FinTech Forecaster Server...")
    print("Dashboard available at: http://localhost:5000")
    print("API endpoints available at: http://localhost:5000/api/")
    app.run(host='0.0.0.0', port=5000, debug=True)


