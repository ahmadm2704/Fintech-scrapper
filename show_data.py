#!/usr/bin/env python3
"""
Data Summary Script
Shows summary of scraped data
"""

import pandas as pd
import os

def show_data_summary():
    """Show summary of all scraped data."""
    print("FinTech Forecaster - Data Summary")
    print("=" * 50)
    
    data_dir = 'data'
    csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv') and not f.startswith('summary')]
    
    if not csv_files:
        print("No data files found!")
        return
    
    print(f"Found {len(csv_files)} data files:")
    print()
    
    for file in csv_files:
        try:
            df = pd.read_csv(os.path.join(data_dir, file))
            symbol = file.split('_')[0]
            
            print(f"Symbol: {symbol}")
            print(f"  Records: {len(df)}")
            print(f"  Date Range: {df['Date'].min()} to {df['Date'].max()}")
            print(f"  Latest Close: ${df['Close'].iloc[-1]:.2f}")
            print(f"  Volume: {df['Volume'].iloc[-1]:,}")
            print(f"  RSI: {df['RSI'].iloc[-1]:.2f}")
            print(f"  SMA_5: ${df['SMA_5'].iloc[-1]:.2f}")
            print(f"  Price Change: {((df['Close'].iloc[-1] - df['Close'].iloc[0]) / df['Close'].iloc[0] * 100):.2f}%")
            print()
            
        except Exception as e:
            print(f"Error reading {file}: {e}")
            print()

if __name__ == '__main__':
    show_data_summary()





