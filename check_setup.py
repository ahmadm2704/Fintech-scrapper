#!/usr/bin/env python3
"""
FinTech Forecaster - Setup Verification Script
Checks if the application is properly configured and ready to run.
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def check_environment():
    """Check environment configuration."""
    print("🔧 Checking Environment Configuration...")
    
    # Load .env file
    load_dotenv()
    
    # Check required environment variables
    required_vars = ['SUPABASE_URL', 'SUPABASE_ANON_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("   Please check your .env file")
        return False
    
    print("✅ Environment variables configured")
    return True

def check_dependencies():
    """Check if all required dependencies are installed."""
    print("\n📦 Checking Dependencies...")
    
    required_packages = [
        'yfinance', 'pandas', 'numpy', 'plotly', 'flask', 
        'supabase', 'scikit-learn', 'statsmodels', 'torch'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package}")
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies installed")
    return True

def check_database_connection():
    """Check database connection."""
    print("\n🗄️ Checking Database Connection...")
    
    try:
        from backend.supabase_client import get_database
        
        db = get_database()
        stats = db.get_database_stats()
        
        print(f"✅ Connected to Supabase")
        print(f"   Historical data: {stats.get('historical_data_count', 0)} records")
        print(f"   News articles: {stats.get('news_count', 0)} records")
        print(f"   Forecasts: {stats.get('forecasts_count', 0)} records")
        print(f"   Symbols: {stats.get('symbols_count', 0)} symbols")
        
        return True
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def check_models():
    """Check if model files exist."""
    print("\n🤖 Checking Model Files...")
    
    models_dir = "models"
    if not os.path.exists(models_dir):
        print("⚠️  Models directory not found (will be created when needed)")
        return True
    
    model_files = [f for f in os.listdir(models_dir) if f.endswith('.pkl') or f.endswith('.pt')]
    
    if model_files:
        print(f"✅ Found {len(model_files)} model files")
        for file in model_files[:5]:  # Show first 5
            print(f"   - {file}")
        if len(model_files) > 5:
            print(f"   ... and {len(model_files) - 5} more")
    else:
        print("ℹ️  No model files found (will be created when training)")
    
    return True

def check_data_directory():
    """Check data directory structure."""
    print("\n📁 Checking Data Directory...")
    
    data_dir = "data"
    if not os.path.exists(data_dir):
        print("ℹ️  Data directory not found (will be created when needed)")
        return True
    
    data_files = [f for f in os.listdir(data_dir) if f.endswith('.csv') or f.endswith('.json')]
    
    if data_files:
        print(f"✅ Found {len(data_files)} data files")
    else:
        print("ℹ️  No data files found (will be created when scraping)")
    
    return True

def test_basic_functionality():
    """Test basic application functionality."""
    print("\n🧪 Testing Basic Functionality...")
    
    try:
        # Test scraper
        from scraper.scrape_live_data import FinTechScraper
        from backend.supabase_client import get_database
        
        db = get_database()
        scraper = FinTechScraper(db)
        
        print("✅ Scraper initialized")
        
        # Test model creation
        from models.traditional_models import create_traditional_model
        from models.neural_models import create_neural_model
        
        arima_model = create_traditional_model('arima')
        print("✅ Traditional models available")
        
        try:
            lstm_model = create_neural_model('lstm')
            print("✅ Neural models available")
        except ImportError:
            print("⚠️  Neural models not available (PyTorch not installed)")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False

def show_usage_examples():
    """Show usage examples."""
    print("\n🚀 Usage Examples:")
    print("=" * 50)
    
    print("\n1. Quick Start:")
    print("   python start.py")
    
    print("\n2. Scrape Data:")
    print("   python main.py scrape --symbol AAPL --days 60")
    
    print("\n3. Train Model:")
    print("   python main.py train --symbol AAPL --model lstm --days 60")
    
    print("\n4. Make Predictions:")
    print("   python main.py predict --symbol AAPL --model lstm --horizon 30")
    
    print("\n5. Run Backtest:")
    print("   python main.py backtest --symbol AAPL --model lstm --strategy momentum")
    
    print("\n6. Compare Models:")
    print("   python main.py compare --symbol AAPL --models arima lstm gru")
    
    print("\n7. Start Web Server:")
    print("   python main.py server")
    
    print("\n8. Start Scheduler:")
    print("   python main.py scheduler --action start")

def main():
    """Main verification function."""
    print("🔍 FinTech Forecaster - Setup Verification")
    print("=" * 50)
    
    checks = [
        check_environment,
        check_dependencies,
        check_database_connection,
        check_models,
        check_data_directory,
        test_basic_functionality
    ]
    
    passed = 0
    total = len(checks)
    
    for check in checks:
        try:
            if check():
                passed += 1
        except Exception as e:
            print(f"❌ Check failed with error: {e}")
    
    print(f"\n📊 Results: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All checks passed! Your FinTech Forecaster is ready to use.")
        show_usage_examples()
        return True
    else:
        print(f"\n⚠️  {total - passed} checks failed. Please fix the issues above.")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)





