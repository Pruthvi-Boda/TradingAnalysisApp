"""
TradingView Data Fetcher
Handles data collection from TradingView for training and real-time analysis
"""

import yfinance as yf
import pandas as pd
import numpy as np
from tradingview_ta import TA_Handler, Interval, Exchange
import requests
import json
from datetime import datetime, timedelta
import time
from typing import List, Dict, Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradingViewDataFetcher:
    def __init__(self):
        self.supported_exchanges = {
            'NASDAQ': 'NASDAQ',
            'NYSE': 'NYSE', 
            'BINANCE': 'BINANCE',
            'COINBASE': 'COINBASE'
        }
        
        self.intervals = {
            '1m': Interval.INTERVAL_1_MINUTE,
            '5m': Interval.INTERVAL_5_MINUTES,
            '15m': Interval.INTERVAL_15_MINUTES,
            '1h': Interval.INTERVAL_1_HOUR,
            '4h': Interval.INTERVAL_4_HOURS,
            '1d': Interval.INTERVAL_1_DAY
        }
    
    def get_historical_data(self, symbol: str, period: str = "2y", interval: str = "1d") -> pd.DataFrame:
        """
        Fetch historical data using yfinance (more reliable for historical data)
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                logger.error(f"No data found for symbol {symbol}")
                return None
                
            # Add technical indicators
            data = self._add_technical_indicators(data)
            
            logger.info(f"Successfully fetched {len(data)} rows for {symbol}")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {str(e)}")
            return None
    
    def get_realtime_analysis(self, symbol: str, exchange: str = "NASDAQ", 
                            interval: str = "1h") -> Optional[Dict]:
        """
        Get real-time technical analysis from TradingView
        """
        try:
            if exchange not in self.supported_exchanges:
                logger.error(f"Exchange {exchange} not supported")
                return None
                
            if interval not in self.intervals:
                logger.error(f"Interval {interval} not supported")
                return None
                
            handler = TA_Handler(
                symbol=symbol,
                screener="america" if exchange in ['NASDAQ', 'NYSE'] else "crypto",
                exchange=self.supported_exchanges[exchange],
                interval=self.intervals[interval]
            )
            
            analysis = handler.get_analysis()
            
            return {
                'symbol': symbol,
                'timestamp': datetime.now(),
                'recommendation': analysis.summary['RECOMMENDATION'],
                'buy_signals': analysis.summary['BUY'],
                'sell_signals': analysis.summary['SELL'],
                'neutral_signals': analysis.summary['NEUTRAL'],
                'oscillators': analysis.oscillators,
                'moving_averages': analysis.moving_averages,
                'indicators': analysis.indicators
            }
            
        except Exception as e:
            logger.error(f"Error getting real-time analysis for {symbol}: {str(e)}")
            return None
    
    def _add_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Add technical indicators to the dataset
        """
        try:
            # Simple Moving Averages
            data['SMA_10'] = data['Close'].rolling(window=10).mean()
            data['SMA_20'] = data['Close'].rolling(window=20).mean()
            data['SMA_50'] = data['Close'].rolling(window=50).mean()
            data['SMA_200'] = data['Close'].rolling(window=200).mean()
            
            # Exponential Moving Averages
            data['EMA_12'] = data['Close'].ewm(span=12).mean()
            data['EMA_26'] = data['Close'].ewm(span=26).mean()
            
            # MACD
            data['MACD'] = data['EMA_12'] - data['EMA_26']
            data['MACD_signal'] = data['MACD'].ewm(span=9).mean()
            data['MACD_histogram'] = data['MACD'] - data['MACD_signal']
            
            # RSI
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            data['RSI'] = 100 - (100 / (1 + rs))
            
            # Bollinger Bands
            rolling_mean = data['Close'].rolling(window=20).mean()
            rolling_std = data['Close'].rolling(window=20).std()
            data['BB_upper'] = rolling_mean + (rolling_std * 2)
            data['BB_lower'] = rolling_mean - (rolling_std * 2)
            data['BB_middle'] = rolling_mean
            
            # Volume indicators
            data['Volume_SMA'] = data['Volume'].rolling(window=20).mean()
            data['Volume_ratio'] = data['Volume'] / data['Volume_SMA']
            
            # Price action features
            data['Price_change'] = data['Close'].pct_change()
            data['High_low_ratio'] = data['High'] / data['Low']
            data['Close_open_ratio'] = data['Close'] / data['Open']
            
            # Volatility
            data['Volatility'] = data['Price_change'].rolling(window=20).std()
            
            return data
            
        except Exception as e:
            logger.error(f"Error adding technical indicators: {str(e)}")
            return data
    
    def get_multiple_symbols(self, symbols: List[str], period: str = "1y") -> Dict[str, pd.DataFrame]:
        """
        Fetch data for multiple symbols
        """
        results = {}
        for symbol in symbols:
            logger.info(f"Fetching data for {symbol}")
            data = self.get_historical_data(symbol, period)
            if data is not None:
                results[symbol] = data
            time.sleep(1)  # Rate limiting
        
        return results
    
    def save_data(self, data: pd.DataFrame, filepath: str):
        """
        Save data to CSV file
        """
        try:
            data.to_csv(filepath)
            logger.info(f"Data saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving data: {str(e)}")

# Example usage
if __name__ == "__main__":
    fetcher = TradingViewDataFetcher()
    
    # Test symbols
    symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'NVDA']
    
    # Fetch historical data
    data = fetcher.get_multiple_symbols(symbols, period="2y")
    
    # Save data
    for symbol, df in data.items():
        fetcher.save_data(df, f"../data/{symbol}_historical.csv")
    
    # Test real-time analysis
    analysis = fetcher.get_realtime_analysis("AAPL", "NASDAQ", "1h")
    if analysis:
        print(json.dumps(analysis, indent=2, default=str))
