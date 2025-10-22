#!/usr/bin/env python3
"""
Quick start script for FinTech Forecaster
Initializes the system and starts the web server.
"""

import sys
import os
import subprocess
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if all required dependencies are installed."""
    try:
        import yfinance
        import pandas
        import numpy
        import plotly
        import flask
        from supabase import create_client
        logger.info("✓ All dependencies are installed")
        return True
    except ImportError as e:
        logger.error(f"✗ Missing dependency: {e}")
        logger.error("Please run: pip install -r requirements.txt")
        return False

def check_supabase():
    """Check if Supabase is accessible."""
    try:
        from supabase import create_client
        import os
        from dotenv import load_dotenv
        
        load_dotenv()
        
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_ANON_KEY')
        
        if not url or not key:
            logger.error("✗ Supabase credentials not found in .env file")
            return False
        
        client = create_client(url, key)
        # Try to access the database
        result = client.table('historical_data').select('*').limit(1).execute()
        logger.info("✓ Supabase connection successful")
        return True
    except Exception as e:
        logger.error(f"✗ Supabase connection failed: {e}")
        logger.error("Please check your Supabase credentials in .env file")
        return False

def initialize_data():
    """Initialize with sample data."""
    try:
        logger.info("Initializing with sample data...")
        
        # Run scraper for a few popular symbols
        symbols = ['AAPL', 'MSFT', 'GOOGL']
        
        for symbol in symbols:
            logger.info(f"Scraping data for {symbol}...")
            result = subprocess.run([
                sys.executable, 'main.py', 'scrape', 
                '--symbol', symbol, '--days', '60'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"✓ Successfully scraped {symbol}")
            else:
                logger.warning(f"⚠ Failed to scrape {symbol}: {result.stderr}")
        
        return True
    except Exception as e:
        logger.error(f"Error initializing data: {e}")
        return False

def start_server():
    """Start the web server."""
    try:
        logger.info("Starting web server...")
        logger.info("Open http://localhost:5000 in your browser")
        logger.info("Press Ctrl+C to stop the server")
        
        # Start the Flask server
        subprocess.run([
            sys.executable, 'main.py', 'server', 
            '--host', '0.0.0.0', '--port', '5000'
        ])
        
    except KeyboardInterrupt:
        logger.info("\nServer stopped by user")
    except Exception as e:
        logger.error(f"Error starting server: {e}")

def main():
    """Main startup function."""
    print("🚀 FinTech Forecaster - Quick Start")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check Supabase
    if not check_supabase():
        logger.warning("Supabase connection failed. Some features may not work.")
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Initialize data
    initialize_data()
    
    # Start server
    start_server()

if __name__ == '__main__':
    main()
