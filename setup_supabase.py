#!/usr/bin/env python3
"""
Supabase Setup Script for FinTech Forecaster
This script helps set up the Supabase database with the required schema.
"""

import os
import sys
import logging
from dotenv import load_dotenv
from supabase import create_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_supabase():
    """Set up Supabase database with required schema."""
    try:
        # Load environment variables
        load_dotenv()
        
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_ANON_KEY')
        
        if not url or not key:
            logger.error("Supabase credentials not found in .env file")
            logger.error("Please ensure SUPABASE_URL and SUPABASE_ANON_KEY are set")
            return False
        
        # Create Supabase client
        supabase = create_client(url, key)
        logger.info("Connected to Supabase successfully")
        
        # Read and execute the schema SQL
        with open('supabase_schema.sql', 'r') as f:
            schema_sql = f.read()
        
        logger.info("Executing database schema...")
        
        # Split the SQL into individual statements
        statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
        
        for i, statement in enumerate(statements):
            if statement:
                try:
                    # Execute each statement
                    result = supabase.rpc('exec_sql', {'sql': statement}).execute()
                    logger.info(f"✓ Executed statement {i+1}/{len(statements)}")
                except Exception as e:
                    # Some statements might fail if tables already exist, that's okay
                    if "already exists" in str(e).lower():
                        logger.info(f"✓ Statement {i+1} skipped (already exists)")
                    else:
                        logger.warning(f"⚠ Statement {i+1} failed: {e}")
        
        logger.info("Database schema setup completed!")
        
        # Test the setup by inserting sample data
        logger.info("Testing database setup...")
        
        # Insert sample historical data
        sample_data = {
            'symbol': 'AAPL',
            'date': '2024-01-01',
            'open': 150.0,
            'high': 155.0,
            'low': 149.0,
            'close': 154.0,
            'volume': 1000000,
            'return': 0.0267,
            'volatility': 0.02,
            'sma_5': 152.0,
            'sma_10': 151.0,
            'sma_20': 150.0,
            'rsi': 65.0,
            'macd': 0.5
        }
        
        result = supabase.table('historical_data').insert(sample_data).execute()
        logger.info("✓ Sample data inserted successfully")
        
        # Clean up test data
        supabase.table('historical_data').delete().eq('symbol', 'AAPL').eq('date', '2024-01-01').execute()
        logger.info("✓ Test data cleaned up")
        
        return True
        
    except Exception as e:
        logger.error(f"Error setting up Supabase: {str(e)}")
        return False

def verify_setup():
    """Verify that the setup was successful."""
    try:
        load_dotenv()
        
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_ANON_KEY')
        
        supabase = create_client(url, key)
        
        # Check if tables exist by querying them
        tables = ['historical_data', 'news', 'forecasts', 'metadata']
        
        for table in tables:
            try:
                result = supabase.table(table).select('*').limit(1).execute()
                logger.info(f"✓ Table '{table}' is accessible")
            except Exception as e:
                logger.error(f"✗ Table '{table}' is not accessible: {e}")
                return False
        
        logger.info("✓ All tables are accessible and ready to use!")
        return True
        
    except Exception as e:
        logger.error(f"Error verifying setup: {str(e)}")
        return False

def main():
    """Main setup function."""
    print("🚀 FinTech Forecaster - Supabase Setup")
    print("=" * 50)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        logger.error("✗ .env file not found")
        logger.error("Please create a .env file with your Supabase credentials")
        return False
    
    # Set up Supabase
    if not setup_supabase():
        logger.error("✗ Supabase setup failed")
        return False
    
    # Verify setup
    if not verify_setup():
        logger.error("✗ Setup verification failed")
        return False
    
    print("\n🎉 Supabase setup completed successfully!")
    print("You can now run the FinTech Forecaster application.")
    print("\nTo start the application:")
    print("  python start.py")
    print("\nOr to use the CLI:")
    print("  python main.py scrape --symbol AAPL --days 60")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)





