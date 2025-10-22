#!/usr/bin/env python3
"""
Simple test script for FinTech Forecaster
Tests the core functionality without Unicode issues
"""

import os
import sys

# Set environment variables directly
os.environ['SUPABASE_URL'] = 'https://oxtatwunohudmfaghrroo.supabase.co'
os.environ['SUPABASE_ANON_KEY'] = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im94dGF0d3Vub2h1ZG1mYWdocm9vIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk3Njg3MjYsImV4cCI6MjA3NTM0NDcyNn0.FhPZ0lSjOrmYuC7uL2yFoADw800jphOH7o7NfSDqylQ'
os.environ['DATABASE_TYPE'] = 'supabase'

def test_supabase_connection():
    """Test Supabase connection."""
    try:
        from supabase import create_client
        
        url = os.environ['SUPABASE_URL']
        key = os.environ['SUPABASE_ANON_KEY']
        
        client = create_client(url, key)
        
        # Test connection by trying to access a table
        result = client.table('historical_data').select('*').limit(1).execute()
        print("SUPABASE: Connection successful!")
        return True
        
    except Exception as e:
        print(f"SUPABASE: Connection failed - {e}")
        return False

def test_data_scraping():
    """Test data scraping for a sample symbol."""
    try:
        import yfinance as yf
        
        # Test yfinance
        ticker = yf.Ticker('AAPL')
        hist = ticker.history(period='5d')
        
        if not hist.empty:
            print(f"SCRAPING: Success! Got {len(hist)} days of AAPL data")
            print(f"         Latest close: ${hist['Close'].iloc[-1]:.2f}")
            return True
        else:
            print("SCRAPING: No data returned")
            return False
            
    except Exception as e:
        print(f"SCRAPING: Failed - {e}")
        return False

def test_models():
    """Test model creation."""
    try:
        from models.traditional_models import create_traditional_model
        
        # Test ARIMA model creation
        arima_model = create_traditional_model('arima')
        print("MODELS: Traditional models available!")
        
        # Test neural models if PyTorch is available
        try:
            from models.neural_models import create_neural_model
            lstm_model = create_neural_model('lstm')
            print("MODELS: Neural models available!")
        except ImportError:
            print("MODELS: Neural models not available (PyTorch not installed)")
        
        return True
        
    except Exception as e:
        print(f"MODELS: Failed - {e}")
        return False

def test_simple_prediction():
    """Test a simple prediction using traditional models."""
    try:
        import yfinance as yf
        import pandas as pd
        from models.traditional_models import create_traditional_model
        
        # Get some data
        ticker = yf.Ticker('AAPL')
        hist = ticker.history(period='30d')
        
        if hist.empty:
            print("PREDICTION: No data available")
            return False
        
        # Prepare data
        hist = hist.reset_index()
        hist['Date'] = hist['Date'].dt.strftime('%Y-%m-%d')
        
        # Create and train a simple model
        model = create_traditional_model('ma', window=5)
        train_result = model.train(hist)
        
        if train_result.get('status') == 'success':
            # Make a prediction
            predictions = model.predict(horizon=5)
            print(f"PREDICTION: Success! Generated {len(predictions)} predictions")
            print(f"           Latest prediction: ${predictions['Close'].iloc[-1]:.2f}")
            return True
        else:
            print(f"PREDICTION: Training failed - {train_result.get('error')}")
            return False
            
    except Exception as e:
        print(f"PREDICTION: Failed - {e}")
        return False

def main():
    """Run all tests."""
    print("FinTech Forecaster - System Test")
    print("=" * 50)
    
    tests = [
        ("Supabase Connection", test_supabase_connection),
        ("Data Scraping", test_data_scraping),
        ("Model Creation", test_models),
        ("Simple Prediction", test_simple_prediction)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\nTesting {test_name}...")
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"ERROR: {test_name} failed - {e}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\nSUCCESS: All tests passed! System is ready.")
        print("\nNext steps:")
        print("1. python main.py scrape --symbol AAPL --days 60")
        print("2. python main.py train --symbol AAPL --model arima --days 60")
        print("3. python main.py predict --symbol AAPL --model arima --horizon 30")
        print("4. python main.py server (web dashboard)")
    else:
        print(f"\nWARNING: {total - passed} tests failed.")
    
    return passed == total

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)





