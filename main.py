#!/usr/bin/env python3
"""
FinTech Forecaster - Main Application
CLI interface and scheduler for the FinTech forecasting system.
"""

import argparse
import sys
import os
import logging
from datetime import datetime, timedelta
import schedule
import time
import threading
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraper.scrape_live_data import FinTechScraper
from backend.supabase_client import get_database, close_database
from models.traditional_models import create_traditional_model
from models.neural_models import create_neural_model
from models.validation import ModelValidator
from models.backtest import Backtester

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('fintech_forecaster.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class FinTechForecaster:
    """Main application class for FinTech Forecaster."""
    
    def __init__(self, database_type: str = None):
        """Initialize the application."""
        self.database_type = database_type or os.getenv('DATABASE_TYPE', 'supabase')
        self.db = None
        self.scraper = None
        self.scheduler_running = False
        
    def initialize(self):
        """Initialize database and scraper."""
        try:
            self.db = get_database(self.database_type)
            self.scraper = FinTechScraper(self.db)
            logger.info(f"Application initialized successfully with {self.database_type}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize application: {str(e)}")
            return False
    
    def scrape_symbol(self, symbol: str, days: int = 60) -> bool:
        """Scrape data for a specific symbol."""
        try:
            logger.info(f"Scraping data for {symbol}")
            result = self.scraper.scrape_symbol(symbol, days=days, save_mongo=True)
            
            if result is not None:
                logger.info(f"Successfully scraped {len(result)} data points for {symbol}")
                return True
            else:
                logger.error(f"Failed to scrape data for {symbol}")
                return False
        except Exception as e:
            logger.error(f"Error scraping {symbol}: {str(e)}")
            return False
    
    def train_model(self, symbol: str, model_type: str, days: int = 60) -> Dict[str, Any]:
        """Train a model for a specific symbol."""
        try:
            logger.info(f"Training {model_type} model for {symbol}")
            
            # Fetch historical data
            hist_data = self.db.fetch_history(symbol, days=days)
            if hist_data.empty:
                return {'status': 'error', 'error': f'No data found for {symbol}'}
            
            # Prepare data
            if 'Date' in hist_data.columns:
                hist_data = hist_data.set_index('Date')
            
            # Create model
            if model_type in ['arima', 'var', 'ma', 'exponential_smoothing']:
                model = create_traditional_model(model_type)
            elif model_type in ['lstm', 'gru', 'transformer']:
                model = create_neural_model(model_type)
            else:
                return {'status': 'error', 'error': f'Unknown model type: {model_type}'}
            
            # Train model
            train_result = model.train(hist_data)
            
            if train_result.get('status') == 'success':
                logger.info(f"Successfully trained {model_type} model for {symbol}")
                
                # Save model
                model_path = f"models/{symbol}_{model_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
                model.save_model(model_path)
                
                return {
                    'status': 'success',
                    'model_path': model_path,
                    'metrics': train_result.get('metrics', {}),
                    'symbol': symbol,
                    'model_type': model_type
                }
            else:
                return {'status': 'error', 'error': train_result.get('error')}
                
        except Exception as e:
            logger.error(f"Error training model for {symbol}: {str(e)}")
            return {'status': 'error', 'error': str(e)}
    
    def predict(self, symbol: str, model_type: str, horizon: int = 24, days: int = 60) -> Dict[str, Any]:
        """Make predictions for a symbol."""
        try:
            logger.info(f"Making predictions for {symbol} using {model_type}")
            
            # Fetch historical data
            hist_data = self.db.fetch_history(symbol, days=days)
            if hist_data.empty:
                return {'status': 'error', 'error': f'No data found for {symbol}'}
            
            # Prepare data
            if 'Date' in hist_data.columns:
                hist_data = hist_data.set_index('Date')
            
            # Create and train model
            if model_type in ['arima', 'var', 'ma', 'exponential_smoothing']:
                model = create_traditional_model(model_type)
            elif model_type in ['lstm', 'gru', 'transformer']:
                model = create_neural_model(model_type)
            else:
                return {'status': 'error', 'error': f'Unknown model type: {model_type}'}
            
            # Train model
            train_result = model.train(hist_data)
            if train_result.get('status') != 'success':
                return {'status': 'error', 'error': f'Training failed: {train_result.get("error")}'}
            
            # Make predictions
            predictions = model.predict(horizon=horizon)
            if predictions.empty:
                return {'status': 'error', 'error': 'Prediction failed'}
            
            # Calculate metrics
            validator = ModelValidator()
            eval_result = validator.evaluate_model(hist_data, model)
            
            metrics = eval_result.get('metrics', {}) if eval_result.get('status') == 'success' else {}
            
            # Save forecast to database
            predicted_values = predictions['Close'].tolist()
            self.db.save_forecast(symbol, model_type, horizon, predicted_values, metrics)
            
            logger.info(f"Successfully generated {horizon} predictions for {symbol}")
            
            return {
                'status': 'success',
                'symbol': symbol,
                'model_type': model_type,
                'horizon': horizon,
                'predictions': predictions.to_dict('records'),
                'metrics': metrics
            }
            
        except Exception as e:
            logger.error(f"Error making predictions for {symbol}: {str(e)}")
            return {'status': 'error', 'error': str(e)}
    
    def backtest(self, symbol: str, model_type: str, strategy: str = 'momentum', 
                days: int = 120, lookback: int = 60) -> Dict[str, Any]:
        """Run backtest for a symbol."""
        try:
            logger.info(f"Running backtest for {symbol} using {model_type}")
            
            # Fetch historical data
            hist_data = self.db.fetch_history(symbol, days=days)
            if hist_data.empty:
                return {'status': 'error', 'error': f'No data found for {symbol}'}
            
            # Prepare data
            if 'Date' in hist_data.columns:
                hist_data = hist_data.set_index('Date')
            
            # Create model
            if model_type in ['arima', 'var', 'ma', 'exponential_smoothing']:
                model = create_traditional_model(model_type)
            elif model_type in ['lstm', 'gru', 'transformer']:
                model = create_neural_model(model_type)
            else:
                return {'status': 'error', 'error': f'Unknown model type: {model_type}'}
            
            # Run backtest
            backtester = Backtester()
            backtest_result = backtester.walk_forward_backtest(
                hist_data, model, lookback=lookback, strategy=strategy
            )
            
            if backtest_result.get('status') == 'success':
                logger.info(f"Successfully completed backtest for {symbol}")
                return backtest_result
            else:
                return {'status': 'error', 'error': backtest_result.get('error')}
                
        except Exception as e:
            logger.error(f"Error running backtest for {symbol}: {str(e)}")
            return {'status': 'error', 'error': str(e)}
    
    def compare_models(self, symbol: str, model_types: List[str], days: int = 60) -> Dict[str, Any]:
        """Compare multiple models for a symbol."""
        try:
            logger.info(f"Comparing models for {symbol}: {model_types}")
            
            # Fetch historical data
            hist_data = self.db.fetch_history(symbol, days=days)
            if hist_data.empty:
                return {'status': 'error', 'error': f'No data found for {symbol}'}
            
            # Prepare data
            if 'Date' in hist_data.columns:
                hist_data = hist_data.set_index('Date')
            
            # Create models
            models = []
            for model_type in model_types:
                try:
                    if model_type in ['arima', 'var', 'ma', 'exponential_smoothing']:
                        model = create_traditional_model(model_type)
                    elif model_type in ['lstm', 'gru', 'transformer']:
                        model = create_neural_model(model_type)
                    else:
                        continue
                    models.append(model)
                except Exception as e:
                    logger.warning(f"Failed to create model {model_type}: {str(e)}")
                    continue
            
            if not models:
                return {'status': 'error', 'error': 'No valid models created'}
            
            # Compare models
            validator = ModelValidator()
            comparison_result = validator.compare_models(hist_data, models)
            
            if comparison_result.get('status') == 'success':
                logger.info(f"Successfully completed model comparison for {symbol}")
                return comparison_result
            else:
                return {'status': 'error', 'error': comparison_result.get('error')}
                
        except Exception as e:
            logger.error(f"Error comparing models for {symbol}: {str(e)}")
            return {'status': 'error', 'error': str(e)}
    
    def daily_update(self):
        """Daily update job - scrape data and retrain models."""
        try:
            logger.info("Starting daily update job")
            
            # Get all symbols
            symbols = self.db.get_available_symbols()
            if not symbols:
                logger.warning("No symbols found for daily update")
                return
            
            # Scrape fresh data for all symbols
            for symbol in symbols:
                try:
                    self.scrape_symbol(symbol, days=60)
                except Exception as e:
                    logger.error(f"Error updating {symbol}: {str(e)}")
                    continue
            
            # Retrain models for top symbols (you can customize this logic)
            top_symbols = symbols[:5]  # Top 5 symbols
            for symbol in top_symbols:
                try:
                    # Train LSTM model
                    self.train_model(symbol, 'lstm', days=60)
                except Exception as e:
                    logger.error(f"Error retraining {symbol}: {str(e)}")
                    continue
            
            logger.info("Daily update job completed")
            
        except Exception as e:
            logger.error(f"Error in daily update job: {str(e)}")
    
    def start_scheduler(self):
        """Start the scheduler for automated tasks."""
        if self.scheduler_running:
            logger.warning("Scheduler is already running")
            return
        
        try:
            # Schedule daily update at 9:00 AM
            schedule.every().day.at("09:00").do(self.daily_update)
            
            # Schedule health check every hour
            schedule.every().hour.do(self.health_check)
            
            self.scheduler_running = True
            logger.info("Scheduler started")
            
            # Run scheduler in a separate thread
            def run_scheduler():
                while self.scheduler_running:
                    schedule.run_pending()
                    time.sleep(60)  # Check every minute
            
            scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
            scheduler_thread.start()
            
        except Exception as e:
            logger.error(f"Error starting scheduler: {str(e)}")
            self.scheduler_running = False
    
    def stop_scheduler(self):
        """Stop the scheduler."""
        self.scheduler_running = False
        schedule.clear()
        logger.info("Scheduler stopped")
    
    def health_check(self):
        """Health check for the system."""
        try:
            # Check database connection
            stats = self.db.get_database_stats()
            
            # Check if we have recent data
            symbols = self.db.get_available_symbols()
            recent_data_count = 0
            
            for symbol in symbols[:3]:  # Check first 3 symbols
                data = self.db.fetch_history(symbol, days=1)
                if not data.empty:
                    recent_data_count += 1
            
            logger.info(f"Health check: {len(symbols)} symbols, {recent_data_count} with recent data")
            
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
    
    def cleanup(self):
        """Cleanup resources."""
        try:
            self.stop_scheduler()
            close_database()
            logger.info("Cleanup completed")
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")

def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(description='FinTech Forecaster CLI')
    parser.add_argument('--database-type', choices=['supabase', 'mongodb'], 
                       default=os.getenv('DATABASE_TYPE', 'supabase'),
                       help='Database type to use (supabase or mongodb)')
    parser.add_argument('--mongo-uri', default='mongodb://localhost:27017/', 
                       help='MongoDB connection URI (if using MongoDB)')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Scrape command
    scrape_parser = subparsers.add_parser('scrape', help='Scrape data for symbols')
    scrape_parser.add_argument('--symbol', required=True, help='Symbol to scrape')
    scrape_parser.add_argument('--days', type=int, default=60, help='Days of data to fetch')
    
    # Train command
    train_parser = subparsers.add_parser('train', help='Train a model')
    train_parser.add_argument('--symbol', required=True, help='Symbol to train on')
    train_parser.add_argument('--model', required=True, 
                             choices=['arima', 'lstm', 'gru', 'transformer', 'var', 'ma'],
                             help='Model type to train')
    train_parser.add_argument('--days', type=int, default=60, help='Days of data to use')
    
    # Predict command
    predict_parser = subparsers.add_parser('predict', help='Make predictions')
    predict_parser.add_argument('--symbol', required=True, help='Symbol to predict')
    predict_parser.add_argument('--model', required=True,
                               choices=['arima', 'lstm', 'gru', 'transformer', 'var', 'ma'],
                               help='Model type to use')
    predict_parser.add_argument('--horizon', type=int, default=24, help='Prediction horizon')
    predict_parser.add_argument('--days', type=int, default=60, help='Days of data to use')
    
    # Backtest command
    backtest_parser = subparsers.add_parser('backtest', help='Run backtest')
    backtest_parser.add_argument('--symbol', required=True, help='Symbol to backtest')
    backtest_parser.add_argument('--model', required=True,
                                choices=['arima', 'lstm', 'gru', 'transformer', 'var', 'ma'],
                                help='Model type to use')
    backtest_parser.add_argument('--strategy', default='momentum',
                                choices=['buy_and_hold', 'momentum', 'mean_reversion', 'threshold'],
                                help='Trading strategy')
    backtest_parser.add_argument('--days', type=int, default=120, help='Days of data to use')
    backtest_parser.add_argument('--lookback', type=int, default=60, help='Lookback period')
    
    # Compare command
    compare_parser = subparsers.add_parser('compare', help='Compare models')
    compare_parser.add_argument('--symbol', required=True, help='Symbol to compare on')
    compare_parser.add_argument('--models', nargs='+', 
                               choices=['arima', 'lstm', 'gru', 'transformer', 'var', 'ma'],
                               default=['arima', 'lstm', 'gru'],
                               help='Models to compare')
    compare_parser.add_argument('--days', type=int, default=60, help='Days of data to use')
    
    # Scheduler command
    scheduler_parser = subparsers.add_parser('scheduler', help='Start scheduler')
    scheduler_parser.add_argument('--action', choices=['start', 'stop'], default='start',
                                 help='Scheduler action')
    
    # Server command
    server_parser = subparsers.add_parser('server', help='Start web server')
    server_parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    server_parser.add_argument('--port', type=int, default=5000, help='Port to bind to')
    server_parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Set environment variables based on CLI args
    if args.database_type == 'mongodb':
        os.environ['DATABASE_TYPE'] = 'mongodb'
        os.environ['MONGODB_URI'] = args.mongo_uri
    else:
        os.environ['DATABASE_TYPE'] = 'supabase'
    
    # Initialize application
    app = FinTechForecaster(args.database_type)
    if not app.initialize():
        logger.error("Failed to initialize application")
        sys.exit(1)
    
    try:
        if args.command == 'scrape':
            success = app.scrape_symbol(args.symbol, args.days)
            if success:
                print(f"Successfully scraped data for {args.symbol}")
            else:
                print(f"Failed to scrape data for {args.symbol}")
                sys.exit(1)
        
        elif args.command == 'train':
            result = app.train_model(args.symbol, args.model, args.days)
            if result['status'] == 'success':
                print(f"Successfully trained {args.model} model for {args.symbol}")
                print(f"Model saved to: {result['model_path']}")
                print(f"Metrics: {result['metrics']}")
            else:
                print(f"Training failed: {result['error']}")
                sys.exit(1)
        
        elif args.command == 'predict':
            result = app.predict(args.symbol, args.model, args.horizon, args.days)
            if result['status'] == 'success':
                print(f"Successfully generated {args.horizon} predictions for {args.symbol}")
                print(f"Metrics: {result['metrics']}")
                print(f"Predictions: {len(result['predictions'])} data points")
            else:
                print(f"Prediction failed: {result['error']}")
                sys.exit(1)
        
        elif args.command == 'backtest':
            result = app.backtest(args.symbol, args.model, args.strategy, args.days, args.lookback)
            if result['status'] == 'success':
                print(f"Successfully completed backtest for {args.symbol}")
                metrics = result['performance_metrics']
                print(f"Total Return: {metrics['total_return']:.2%}")
                print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
                print(f"Max Drawdown: {metrics['max_drawdown']:.2%}")
            else:
                print(f"Backtest failed: {result['error']}")
                sys.exit(1)
        
        elif args.command == 'compare':
            result = app.compare_models(args.symbol, args.models, args.days)
            if result['status'] == 'success':
                print(f"Successfully completed model comparison for {args.symbol}")
                comparison = result['comparison']
                print("\nModel Comparison Results:")
                print(comparison.to_string(index=False))
            else:
                print(f"Comparison failed: {result['error']}")
                sys.exit(1)
        
        elif args.command == 'scheduler':
            if args.action == 'start':
                app.start_scheduler()
                print("Scheduler started. Press Ctrl+C to stop.")
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    app.stop_scheduler()
                    print("\nScheduler stopped.")
            else:
                app.stop_scheduler()
                print("Scheduler stopped.")
        
        elif args.command == 'server':
            # Import and run the Flask app
            from backend.api import app as flask_app
            flask_app.run(host=args.host, port=args.port, debug=args.debug)
    
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        sys.exit(1)
    finally:
        app.cleanup()

if __name__ == '__main__':
    main()
