-- Supabase Schema for FinTech Forecaster
-- Run this SQL in your Supabase SQL editor to create the required tables

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Historical Data Table
CREATE TABLE IF NOT EXISTS historical_data (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    date DATE NOT NULL,
    open DECIMAL(15, 4),
    high DECIMAL(15, 4),
    low DECIMAL(15, 4),
    close DECIMAL(15, 4),
    volume BIGINT,
    return DECIMAL(10, 6),
    volatility DECIMAL(10, 6),
    sma_5 DECIMAL(15, 4),
    sma_10 DECIMAL(15, 4),
    sma_20 DECIMAL(15, 4),
    rsi DECIMAL(5, 2),
    macd DECIMAL(10, 6),
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- News Data Table
CREATE TABLE IF NOT EXISTS news (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    date DATE NOT NULL,
    headline TEXT,
    summary TEXT,
    url TEXT,
    source VARCHAR(100),
    sentiment DECIMAL(3, 2), -- -1.00 to 1.00
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Forecasts Table
CREATE TABLE IF NOT EXISTS forecasts (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    model_name VARCHAR(50) NOT NULL,
    horizon INTEGER NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    predicted_values JSONB NOT NULL,
    metrics JSONB,
    additional_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Metadata Table
CREATE TABLE IF NOT EXISTS metadata (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    symbol VARCHAR(10) UNIQUE NOT NULL,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_historical_data_symbol_date ON historical_data(symbol, date);
CREATE INDEX IF NOT EXISTS idx_historical_data_symbol ON historical_data(symbol);
CREATE INDEX IF NOT EXISTS idx_historical_data_date ON historical_data(date);

CREATE INDEX IF NOT EXISTS idx_news_symbol_date ON news(symbol, date);
CREATE INDEX IF NOT EXISTS idx_news_symbol ON news(symbol);
CREATE INDEX IF NOT EXISTS idx_news_date ON news(date);

CREATE INDEX IF NOT EXISTS idx_forecasts_symbol_timestamp ON forecasts(symbol, timestamp);
CREATE INDEX IF NOT EXISTS idx_forecasts_symbol ON forecasts(symbol);
CREATE INDEX IF NOT EXISTS idx_forecasts_model_name ON forecasts(model_name);

CREATE INDEX IF NOT EXISTS idx_metadata_symbol ON metadata(symbol);

-- Create unique constraint for historical data (symbol, date)
CREATE UNIQUE INDEX IF NOT EXISTS idx_historical_data_unique ON historical_data(symbol, date);

-- Create RLS (Row Level Security) policies
ALTER TABLE historical_data ENABLE ROW LEVEL SECURITY;
ALTER TABLE news ENABLE ROW LEVEL SECURITY;
ALTER TABLE forecasts ENABLE ROW LEVEL SECURITY;
ALTER TABLE metadata ENABLE ROW LEVEL SECURITY;

-- Allow all operations for authenticated users
CREATE POLICY "Allow all operations for authenticated users" ON historical_data
    FOR ALL USING (auth.role() = 'authenticated');

CREATE POLICY "Allow all operations for authenticated users" ON news
    FOR ALL USING (auth.role() = 'authenticated');

CREATE POLICY "Allow all operations for authenticated users" ON forecasts
    FOR ALL USING (auth.role() = 'authenticated');

CREATE POLICY "Allow all operations for authenticated users" ON metadata
    FOR ALL USING (auth.role() = 'authenticated');

-- Allow anonymous access for public API
CREATE POLICY "Allow anonymous read access" ON historical_data
    FOR SELECT USING (true);

CREATE POLICY "Allow anonymous read access" ON news
    FOR SELECT USING (true);

CREATE POLICY "Allow anonymous read access" ON forecasts
    FOR SELECT USING (true);

CREATE POLICY "Allow anonymous read access" ON metadata
    FOR SELECT USING (true);

-- Create functions for automatic timestamp updates
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for automatic timestamp updates
CREATE TRIGGER update_historical_data_updated_at 
    BEFORE UPDATE ON historical_data 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_metadata_updated_at 
    BEFORE UPDATE ON metadata 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create a function to get database statistics
CREATE OR REPLACE FUNCTION get_database_stats()
RETURNS JSON AS $$
DECLARE
    result JSON;
BEGIN
    SELECT json_build_object(
        'historical_data_count', (SELECT COUNT(*) FROM historical_data),
        'news_count', (SELECT COUNT(*) FROM news),
        'forecasts_count', (SELECT COUNT(*) FROM forecasts),
        'symbols_count', (SELECT COUNT(DISTINCT symbol) FROM historical_data),
        'collections', json_build_array('historical_data', 'news', 'forecasts', 'metadata')
    ) INTO result;
    
    RETURN result;
END;
$$ LANGUAGE plpgsql;

-- Create a function to clean old data
CREATE OR REPLACE FUNCTION clean_old_data(
    symbol_param VARCHAR(10),
    days_to_keep INTEGER DEFAULT 365
)
RETURNS JSON AS $$
DECLARE
    cutoff_date DATE;
    hist_deleted INTEGER;
    news_deleted INTEGER;
    forecast_deleted INTEGER;
    result JSON;
BEGIN
    cutoff_date := CURRENT_DATE - INTERVAL '1 day' * days_to_keep;
    
    -- Delete old historical data
    DELETE FROM historical_data 
    WHERE symbol = symbol_param AND date < cutoff_date;
    GET DIAGNOSTICS hist_deleted = ROW_COUNT;
    
    -- Delete old news data
    DELETE FROM news 
    WHERE symbol = symbol_param AND date < cutoff_date;
    GET DIAGNOSTICS news_deleted = ROW_COUNT;
    
    -- Delete old forecasts (keep last 30 days)
    DELETE FROM forecasts 
    WHERE symbol = symbol_param 
    AND timestamp < (NOW() - INTERVAL '30 days');
    GET DIAGNOSTICS forecast_deleted = ROW_COUNT;
    
    SELECT json_build_object(
        'historical_deleted', hist_deleted,
        'news_deleted', news_deleted,
        'forecasts_deleted', forecast_deleted,
        'cutoff_date', cutoff_date
    ) INTO result;
    
    RETURN result;
END;
$$ LANGUAGE plpgsql;

-- Insert some sample data (optional)
INSERT INTO metadata (symbol, data) VALUES 
('AAPL', '{"name": "Apple Inc.", "sector": "Technology", "exchange": "NASDAQ"}'),
('MSFT', '{"name": "Microsoft Corporation", "sector": "Technology", "exchange": "NASDAQ"}'),
('GOOGL', '{"name": "Alphabet Inc.", "sector": "Technology", "exchange": "NASDAQ"}'),
('TSLA', '{"name": "Tesla Inc.", "sector": "Automotive", "exchange": "NASDAQ"}'),
('BTC-USD', '{"name": "Bitcoin", "sector": "Cryptocurrency", "exchange": "N/A"}')
ON CONFLICT (symbol) DO NOTHING;

-- Grant necessary permissions
GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT ALL ON ALL TABLES IN SCHEMA public TO anon, authenticated;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO anon, authenticated;

