#!/usr/bin/env python3
"""
FinTech Forecaster - Local Data Pipeline Test
Tests the complete pipeline using local CSV data
"""

import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_local_pipeline():
    """Test the complete pipeline using local data."""
    print("FinTech Forecaster - Local Pipeline Test")
    print("=" * 50)
    
    # Step 1: Load the scraped data
    print("\n1. Loading scraped data...")
    try:
        csv_files = [f for f in os.listdir('data') if f.endswith('.csv')]
        if not csv_files:
            print("ERROR: No CSV files found in data directory")
            return False
        
        latest_file = max(csv_files, key=lambda x: os.path.getctime(os.path.join('data', x)))
        data_path = os.path.join('data', latest_file)
        
        df = pd.read_csv(data_path)
        print(f"SUCCESS: Loaded {len(df)} records from {latest_file}")
        print(f"         Columns: {list(df.columns)}")
        print(f"         Date range: {df['Date'].min()} to {df['Date'].max()}")
        print(f"         Latest close: ${df['Close'].iloc[-1]:.2f}")
        
    except Exception as e:
        print(f"ERROR: Failed to load data - {e}")
        return False
    
    # Step 2: Test traditional models
    print("\n2. Testing traditional models...")
    try:
        from models.traditional_models import create_traditional_model
        
        # Test Moving Average model
        ma_model = create_traditional_model('ma', window=5)
        print("SUCCESS: Moving Average model created")
        
        # Test ARIMA model
        arima_model = create_traditional_model('arima', order=(1, 1, 1))
        print("SUCCESS: ARIMA model created")
        
    except Exception as e:
        print(f"ERROR: Model creation failed - {e}")
        return False
    
    # Step 3: Train and predict with Moving Average
    print("\n3. Training Moving Average model...")
    try:
        # Prepare data for training
        train_data = df.copy()
        train_data = train_data.set_index('Date')
        
        # Train the model
        train_result = ma_model.train(train_data)
        
        if train_result.get('status') == 'success':
            print("SUCCESS: Moving Average model trained")
            print(f"         Training metrics: {train_result.get('metrics', {})}")
            
            # Make predictions
            predictions = ma_model.predict(horizon=5)
            print(f"SUCCESS: Generated {len(predictions)} predictions")
            print(f"         Prediction dates: {predictions['Date'].tolist()}")
            print(f"         Predicted prices: {predictions['Close'].round(2).tolist()}")
            
        else:
            print(f"ERROR: Training failed - {train_result.get('error')}")
            return False
            
    except Exception as e:
        print(f"ERROR: Training/prediction failed - {e}")
        return False
    
    # Step 4: Test validation framework
    print("\n4. Testing validation framework...")
    try:
        from models.validation import ModelValidator
        
        validator = ModelValidator()
        
        # Split data chronologically
        train_data, test_data = validator.chronological_split(df, test_size=0.3)
        
        print(f"SUCCESS: Data split - {len(train_data)} train, {len(test_data)} test")
        
        # Train on training data
        train_data_indexed = train_data.set_index('Date')
        train_result = ma_model.train(train_data_indexed)
        
        if train_result.get('status') == 'success':
            # Evaluate on test data
            eval_result = validator.evaluate_model(df, ma_model)
            
            if eval_result.get('status') == 'success':
                metrics = eval_result.get('metrics', {})
                print(f"SUCCESS: Model evaluation completed")
                print(f"         RMSE: {metrics.get('rmse', 0):.4f}")
                print(f"         MAE: {metrics.get('mae', 0):.4f}")
                print(f"         MAPE: {metrics.get('mape', 0):.2f}%")
                print(f"         R²: {metrics.get('r2', 0):.4f}")
            else:
                print(f"ERROR: Evaluation failed - {eval_result.get('error')}")
                return False
        else:
            print(f"ERROR: Training failed - {train_result.get('error')}")
            return False
            
    except Exception as e:
        print(f"ERROR: Validation failed - {e}")
        return False
    
    # Step 5: Test backtesting
    print("\n5. Testing backtesting framework...")
    try:
        from models.backtest import Backtester
        
        backtester = Backtester()
        
        # Run walk-forward backtest
        backtest_result = backtester.walk_forward_backtest(
            df.set_index('Date'), ma_model, lookback=10, strategy='momentum'
        )
        
        if backtest_result.get('status') == 'success':
            metrics = backtest_result.get('performance_metrics', {})
            print(f"SUCCESS: Backtest completed")
            print(f"         Total Return: {metrics.get('total_return', 0):.2%}")
            print(f"         Sharpe Ratio: {metrics.get('sharpe_ratio', 0):.2f}")
            print(f"         Max Drawdown: {metrics.get('max_drawdown', 0):.2%}")
            print(f"         Win Rate: {metrics.get('win_rate', 0):.2%}")
            print(f"         Number of trades: {metrics.get('num_trades', 0)}")
        else:
            print(f"ERROR: Backtest failed - {backtest_result.get('error')}")
            return False
            
    except Exception as e:
        print(f"ERROR: Backtesting failed - {e}")
        return False
    
    # Step 6: Test visualization
    print("\n6. Testing visualization...")
    try:
        from viz.plotting import render_candlestick
        
        # Create a simple candlestick chart
        chart_html = render_candlestick('AAPL', df, predictions)
        
        if chart_html and 'plotly' in chart_html.lower():
            print("SUCCESS: Candlestick chart generated")
            print(f"         Chart HTML length: {len(chart_html)} characters")
        else:
            print("ERROR: Chart generation failed")
            return False
            
    except Exception as e:
        print(f"ERROR: Visualization failed - {e}")
        return False
    
    print("\n" + "=" * 50)
    print("PIPELINE TEST COMPLETED SUCCESSFULLY!")
    print("=" * 50)
    
    print("\nSummary of tested components:")
    print("✓ Data loading and processing")
    print("✓ Traditional model creation (ARIMA, Moving Average)")
    print("✓ Model training and prediction")
    print("✓ Validation framework with chronological split")
    print("✓ Model evaluation with metrics (RMSE, MAE, MAPE, R²)")
    print("✓ Backtesting framework with walk-forward validation")
    print("✓ Performance metrics (Sharpe Ratio, Drawdown, Win Rate)")
    print("✓ Visualization with Plotly candlestick charts")
    
    print("\nThe FinTech Forecaster system is fully functional!")
    print("All core components are working correctly.")
    
    return True

def main():
    """Main test function."""
    try:
        success = test_local_pipeline()
        return success
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)





