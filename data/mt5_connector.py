try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    mt5 = None

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st
import os

class MT5Connector:
    def __init__(self):
        self.connected = False
        self.connect()
    
    def connect(self):
        """Initialize connection to MT5"""
        if not MT5_AVAILABLE:
            self.connected = False
            return False
            
        try:
            # Get MT5 path from environment or use default
            mt5_path = os.getenv("MT5_PATH", "")
            
            if mt5_path:
                if not mt5.initialize(path=mt5_path):
                    if not mt5.initialize():
                        return False
            else:
                if not mt5.initialize():
                    return False
            
            self.connected = True
            return True
        except Exception as e:
            st.error(f"Failed to connect to MT5: {str(e)}")
            self.connected = False
            return False
    
    def disconnect(self):
        """Close MT5 connection"""
        mt5.shutdown()
        self.connected = False
    
    def check_connection(self):
        """Check if MT5 is connected"""
        if not self.connected:
            return False
        
        try:
            # Try to get terminal info to verify connection
            terminal_info = mt5.terminal_info()
            return terminal_info is not None
        except:
            self.connected = False
            return False
    
    def get_rates(self, symbol, timeframe, days):
        """Get historical rates for a symbol"""
        if not self.check_connection():
            # Return dummy data if MT5 is not connected for development
            return self._get_dummy_data(symbol, timeframe, days)
        
        try:
            # Convert timeframe string to MT5 constant
            timeframe_map = {
                "1M": mt5.TIMEFRAME_M1,
                "5M": mt5.TIMEFRAME_M5,
                "15M": mt5.TIMEFRAME_M15,
                "1H": mt5.TIMEFRAME_H1,
                "4H": mt5.TIMEFRAME_H4,
                "1D": mt5.TIMEFRAME_D1
            }
            
            mt5_timeframe = timeframe_map.get(timeframe, mt5.TIMEFRAME_H1)
            
            # Calculate the number of bars to fetch
            bars_per_day = {
                "1M": 1440,
                "5M": 288,
                "15M": 96,
                "1H": 24,
                "4H": 6,
                "1D": 1
            }
            
            count = bars_per_day.get(timeframe, 24) * days
            
            # Get rates
            rates = mt5.copy_rates_from_pos(symbol, mt5_timeframe, 0, count)
            
            if rates is None or len(rates) == 0:
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            df.set_index('time', inplace=True)
            
            return df
            
        except Exception as e:
            st.error(f"Error fetching rates: {str(e)}")
            return self._get_dummy_data(symbol, timeframe, days)
    
    def get_current_price(self, symbol):
        """Get current bid/ask prices for a symbol"""
        if not self.check_connection():
            return self._get_dummy_current_price(symbol)
        
        try:
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                return None
            
            return {
                'bid': tick.bid,
                'ask': tick.ask,
                'spread': tick.ask - tick.bid,
                'time': datetime.fromtimestamp(tick.time)
            }
        except Exception as e:
            st.error(f"Error fetching current price: {str(e)}")
            return self._get_dummy_current_price(symbol)
    
    def get_symbol_info(self, symbol):
        """Get symbol information"""
        if not self.check_connection():
            return self._get_dummy_symbol_info(symbol)
        
        try:
            info = mt5.symbol_info(symbol)
            if info is None:
                return None
            
            return {
                'spread': info.spread,
                'digits': info.digits,
                'point': info.point,
                'trade_contract_size': info.trade_contract_size,
                'margin_initial': info.margin_initial,
                'currency_base': info.currency_base,
                'currency_profit': info.currency_profit,
                'currency_margin': info.currency_margin
            }
        except Exception as e:
            st.error(f"Error fetching symbol info: {str(e)}")
            return self._get_dummy_symbol_info(symbol)
    
    def _get_dummy_data(self, symbol, timeframe, days):
        """Generate realistic dummy data for development/demo purposes"""
        # Base prices for major currency pairs
        base_prices = {
            "EURUSD": 1.0950,
            "GBPUSD": 1.2680,
            "USDJPY": 149.50,
            "USDCHF": 0.8920,
            "AUDUSD": 0.6720,
            "USDCAD": 1.3580,
            "NZDUSD": 0.6180,
            "EURGBP": 0.8640,
            "EURJPY": 163.80,
            "GBPJPY": 189.40
        }
        
        base_price = base_prices.get(symbol, 1.0000)
        
        # Calculate number of data points
        bars_per_day = {
            "1M": 1440,
            "5M": 288,
            "15M": 96,
            "1H": 24,
            "4H": 6,
            "1D": 1
        }
        
        count = bars_per_day.get(timeframe, 24) * days
        
        # Generate time index
        if timeframe == "1M":
            freq = "1T"
        elif timeframe == "5M":
            freq = "5T"
        elif timeframe == "15M":
            freq = "15T"
        elif timeframe == "1H":
            freq = "1H"
        elif timeframe == "4H":
            freq = "4H"
        else:  # 1D
            freq = "1D"
        
        end_time = datetime.now()
        start_time = end_time - timedelta(days=days)
        time_index = pd.date_range(start=start_time, end=end_time, freq=freq)[:count]
        
        # Generate realistic price movements
        np.random.seed(42)  # For reproducible "random" data
        
        # Generate returns using a random walk with small volatility
        returns = np.random.normal(0, 0.001, count)  # Small daily volatility
        
        # Add some trend and mean reversion
        trend = np.linspace(-0.002, 0.002, count)
        returns += trend
        
        # Generate prices
        prices = [base_price]
        for i in range(1, count):
            new_price = prices[-1] * (1 + returns[i])
            prices.append(new_price)
        
        prices = np.array(prices)
        
        # Generate OHLC data
        volatility = np.random.uniform(0.0005, 0.002, count)
        
        open_prices = prices
        high_prices = open_prices + np.random.uniform(0, volatility) * open_prices
        low_prices = open_prices - np.random.uniform(0, volatility) * open_prices
        close_prices = np.roll(open_prices, -1)
        close_prices[-1] = open_prices[-1] + returns[-1] * open_prices[-1]
        
        # Ensure OHLC consistency
        for i in range(count):
            high_prices[i] = max(open_prices[i], high_prices[i], low_prices[i], close_prices[i])
            low_prices[i] = min(open_prices[i], high_prices[i], low_prices[i], close_prices[i])
        
        # Generate volume
        volume = np.random.randint(100, 1000, count)
        
        # Create DataFrame
        df = pd.DataFrame({
            'open': open_prices,
            'high': high_prices,
            'low': low_prices,
            'close': close_prices,
            'tick_volume': volume,
            'spread': np.random.randint(1, 5, count),
            'real_volume': volume
        }, index=time_index)
        
        return df
    
    def _get_dummy_current_price(self, symbol):
        """Generate dummy current price"""
        base_prices = {
            "EURUSD": 1.0950,
            "GBPUSD": 1.2680,
            "USDJPY": 149.50,
            "USDCHF": 0.8920,
            "AUDUSD": 0.6720,
            "USDCAD": 1.3580,
            "NZDUSD": 0.6180,
            "EURGBP": 0.8640,
            "EURJPY": 163.80,
            "GBPJPY": 189.40
        }
        
        base_price = base_prices.get(symbol, 1.0000)
        spread = 0.00015  # 1.5 pips spread
        
        return {
            'bid': base_price - spread/2,
            'ask': base_price + spread/2,
            'spread': spread,
            'time': datetime.now()
        }
    
    def _get_dummy_symbol_info(self, symbol):
        """Generate dummy symbol information"""
        return {
            'spread': 15,
            'digits': 5,
            'point': 0.00001,
            'trade_contract_size': 100000,
            'margin_initial': 0.02,
            'currency_base': symbol[:3],
            'currency_profit': symbol[3:],
            'currency_margin': 'USD'
        }
