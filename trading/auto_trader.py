"""
Automated Trading System for Forex Simulator
Detects market entry points and places orders automatically
"""

import pandas as pd
import numpy as np
from datetime import datetime
import time

class AutoTrader:
    def __init__(self, portfolio, mt5_connector):
        self.portfolio = portfolio
        self.mt5_connector = mt5_connector
        self.is_active = False
        self.strategies = {
            'sma_crossover': True,
            'rsi_oversold_overbought': True,
            'macd_signal': True,
            'support_resistance': True
        }
        self.risk_per_trade = 0.02  # 2% risk per trade
        self.min_confidence = 0.7   # Minimum confidence for trade entry
        
    def start_auto_trading(self):
        """Start the automated trading system"""
        self.is_active = True
        
    def stop_auto_trading(self):
        """Stop the automated trading system"""
        self.is_active = False
        
    def analyze_entry_points(self, symbol, timeframe, data_range=50):
        """Analyze market data for potential entry points"""
        if not self.is_active:
            return []
            
        # Get market data
        df = self.mt5_connector.get_rates(symbol, timeframe, data_range)
        if df is None or df.empty:
            return []
            
        signals = []
        
        # Strategy 1: SMA Crossover
        if self.strategies['sma_crossover']:
            signal = self._detect_sma_crossover(df, symbol)
            if signal:
                signals.append(signal)
                
        # Strategy 2: RSI Oversold/Overbought
        if self.strategies['rsi_oversold_overbought']:
            signal = self._detect_rsi_signal(df, symbol)
            if signal:
                signals.append(signal)
                
        # Strategy 3: MACD Signal
        if self.strategies['macd_signal']:
            signal = self._detect_macd_signal(df, symbol)
            if signal:
                signals.append(signal)
                
        # Strategy 4: Support/Resistance Breakout
        if self.strategies['support_resistance']:
            signal = self._detect_breakout_signal(df, symbol)
            if signal:
                signals.append(signal)
                
        return signals
    
    def _detect_sma_crossover(self, df, symbol):
        """Detect SMA crossover signals"""
        try:
            # Calculate SMAs
            sma_fast = df['close'].rolling(window=10).mean()
            sma_slow = df['close'].rolling(window=20).mean()
            
            if len(sma_fast) < 3 or len(sma_slow) < 3:
                return None
                
            # Check for crossover
            current_fast = sma_fast.iloc[-1]
            current_slow = sma_slow.iloc[-1]
            prev_fast = sma_fast.iloc[-2]
            prev_slow = sma_slow.iloc[-2]
            
            # Bullish crossover (fast crosses above slow)
            if prev_fast <= prev_slow and current_fast > current_slow:
                return {
                    'symbol': symbol,
                    'strategy': 'SMA Crossover',
                    'signal': 'BUY',
                    'confidence': 0.75,
                    'entry_price': df['close'].iloc[-1],
                    'stop_loss': df['close'].iloc[-1] * 0.995,  # 0.5% stop loss
                    'take_profit': df['close'].iloc[-1] * 1.01,  # 1% take profit
                    'reason': f'Fast SMA ({current_fast:.5f}) crossed above Slow SMA ({current_slow:.5f})'
                }
                
            # Bearish crossover (fast crosses below slow)
            elif prev_fast >= prev_slow and current_fast < current_slow:
                return {
                    'symbol': symbol,
                    'strategy': 'SMA Crossover',
                    'signal': 'SELL',
                    'confidence': 0.75,
                    'entry_price': df['close'].iloc[-1],
                    'stop_loss': df['close'].iloc[-1] * 1.005,  # 0.5% stop loss
                    'take_profit': df['close'].iloc[-1] * 0.99,  # 1% take profit
                    'reason': f'Fast SMA ({current_fast:.5f}) crossed below Slow SMA ({current_slow:.5f})'
                }
                
        except Exception as e:
            print(f"Error in SMA crossover detection: {e}")
            
        return None
    
    def _detect_rsi_signal(self, df, symbol):
        """Detect RSI oversold/overbought signals"""
        try:
            # Calculate RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            if len(rsi) < 2:
                return None
                
            current_rsi = rsi.iloc[-1]
            prev_rsi = rsi.iloc[-2]
            
            # RSI oversold (below 30) and starting to rise
            if current_rsi < 35 and current_rsi > prev_rsi and prev_rsi < 30:
                return {
                    'symbol': symbol,
                    'strategy': 'RSI Oversold',
                    'signal': 'BUY',
                    'confidence': 0.8,
                    'entry_price': df['close'].iloc[-1],
                    'stop_loss': df['close'].iloc[-1] * 0.992,  # 0.8% stop loss
                    'take_profit': df['close'].iloc[-1] * 1.015,  # 1.5% take profit
                    'reason': f'RSI oversold recovery: {current_rsi:.1f} (was {prev_rsi:.1f})'
                }
                
            # RSI overbought (above 70) and starting to fall
            elif current_rsi > 65 and current_rsi < prev_rsi and prev_rsi > 70:
                return {
                    'symbol': symbol,
                    'strategy': 'RSI Overbought',
                    'signal': 'SELL',
                    'confidence': 0.8,
                    'entry_price': df['close'].iloc[-1],
                    'stop_loss': df['close'].iloc[-1] * 1.008,  # 0.8% stop loss
                    'take_profit': df['close'].iloc[-1] * 0.985,  # 1.5% take profit
                    'reason': f'RSI overbought decline: {current_rsi:.1f} (was {prev_rsi:.1f})'
                }
                
        except Exception as e:
            print(f"Error in RSI signal detection: {e}")
            
        return None
    
    def _detect_macd_signal(self, df, symbol):
        """Detect MACD signal line crossover"""
        try:
            # Calculate MACD
            ema12 = df['close'].ewm(span=12).mean()
            ema26 = df['close'].ewm(span=26).mean()
            macd_line = ema12 - ema26
            signal_line = macd_line.ewm(span=9).mean()
            
            if len(macd_line) < 3 or len(signal_line) < 3:
                return None
                
            current_macd = macd_line.iloc[-1]
            current_signal = signal_line.iloc[-1]
            prev_macd = macd_line.iloc[-2]
            prev_signal = signal_line.iloc[-2]
            
            # Bullish crossover (MACD crosses above signal)
            if prev_macd <= prev_signal and current_macd > current_signal:
                return {
                    'symbol': symbol,
                    'strategy': 'MACD Bullish',
                    'signal': 'BUY',
                    'confidence': 0.85,
                    'entry_price': df['close'].iloc[-1],
                    'stop_loss': df['close'].iloc[-1] * 0.993,  # 0.7% stop loss
                    'take_profit': df['close'].iloc[-1] * 1.012,  # 1.2% take profit
                    'reason': f'MACD bullish crossover: {current_macd:.6f} > {current_signal:.6f}'
                }
                
            # Bearish crossover (MACD crosses below signal)
            elif prev_macd >= prev_signal and current_macd < current_signal:
                return {
                    'symbol': symbol,
                    'strategy': 'MACD Bearish',
                    'signal': 'SELL',
                    'confidence': 0.85,
                    'entry_price': df['close'].iloc[-1],
                    'stop_loss': df['close'].iloc[-1] * 1.007,  # 0.7% stop loss
                    'take_profit': df['close'].iloc[-1] * 0.988,  # 1.2% take profit
                    'reason': f'MACD bearish crossover: {current_macd:.6f} < {current_signal:.6f}'
                }
                
        except Exception as e:
            print(f"Error in MACD signal detection: {e}")
            
        return None
    
    def _detect_breakout_signal(self, df, symbol):
        """Detect support/resistance breakout signals"""
        try:
            if len(df) < 20:
                return None
                
            # Calculate support and resistance levels
            recent_highs = df['high'].rolling(window=10).max()
            recent_lows = df['low'].rolling(window=10).min()
            
            current_price = df['close'].iloc[-1]
            resistance = recent_highs.iloc[-2]  # Previous resistance
            support = recent_lows.iloc[-2]      # Previous support
            
            # Resistance breakout
            if current_price > resistance * 1.001:  # 0.1% buffer
                return {
                    'symbol': symbol,
                    'strategy': 'Resistance Breakout',
                    'signal': 'BUY',
                    'confidence': 0.9,
                    'entry_price': current_price,
                    'stop_loss': resistance * 0.998,  # Just below resistance
                    'take_profit': current_price * 1.02,  # 2% target
                    'reason': f'Price broke resistance at {resistance:.5f}, now at {current_price:.5f}'
                }
                
            # Support breakdown
            elif current_price < support * 0.999:  # 0.1% buffer
                return {
                    'symbol': symbol,
                    'strategy': 'Support Breakdown',
                    'signal': 'SELL',
                    'confidence': 0.9,
                    'entry_price': current_price,
                    'stop_loss': support * 1.002,  # Just above support
                    'take_profit': current_price * 0.98,  # 2% target
                    'reason': f'Price broke support at {support:.5f}, now at {current_price:.5f}'
                }
                
        except Exception as e:
            print(f"Error in breakout signal detection: {e}")
            
        return None
    
    def calculate_position_size(self, signal, account_balance):
        """Calculate optimal position size based on risk management"""
        try:
            entry_price = signal['entry_price']
            stop_loss = signal['stop_loss']
            
            # Calculate risk per pip
            risk_pips = abs(entry_price - stop_loss) * 10000  # Convert to pips
            
            # Calculate maximum risk amount
            max_risk_amount = account_balance * self.risk_per_trade
            
            # Calculate position size (lots)
            pip_value = 1.0  # Assuming $1 per pip for simplicity
            position_size = max_risk_amount / (risk_pips * pip_value)
            
            # Limit position size to reasonable range
            position_size = max(0.01, min(position_size, 10.0))
            
            return round(position_size, 2)
            
        except Exception as e:
            print(f"Error calculating position size: {e}")
            return 0.01
    
    def execute_trade(self, signal):
        """Execute a trade based on the signal"""
        try:
            account_balance = self.portfolio.get_equity()
            position_size = self.calculate_position_size(signal, account_balance)
            
            # Place the trade
            if signal['signal'] == 'BUY':
                success = self.portfolio.open_position(
                    signal['symbol'], 
                    'BUY', 
                    position_size, 
                    signal['entry_price']
                )
            else:
                success = self.portfolio.open_position(
                    signal['symbol'], 
                    'SELL', 
                    position_size, 
                    signal['entry_price']
                )
            
            if success:
                return {
                    'status': 'executed',
                    'symbol': signal['symbol'],
                    'action': signal['signal'],
                    'size': position_size,
                    'price': signal['entry_price'],
                    'strategy': signal['strategy'],
                    'reason': signal['reason'],
                    'stop_loss': signal['stop_loss'],
                    'take_profit': signal['take_profit'],
                    'timestamp': datetime.now()
                }
            else:
                return {
                    'status': 'failed',
                    'reason': 'Insufficient balance or portfolio error'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'reason': f'Trade execution error: {str(e)}'
            }
    
    def get_active_strategies(self):
        """Get list of currently active strategies"""
        return [strategy for strategy, active in self.strategies.items() if active]
    
    def toggle_strategy(self, strategy_name, enabled):
        """Enable or disable a specific strategy"""
        if strategy_name in self.strategies:
            self.strategies[strategy_name] = enabled
            
    def set_risk_per_trade(self, risk_percentage):
        """Set the risk percentage per trade (0.01 = 1%)"""
        self.risk_per_trade = max(0.001, min(risk_percentage, 0.1))  # Between 0.1% and 10%
        
    def get_status(self):
        """Get current auto-trader status"""
        return {
            'is_active': self.is_active,
            'active_strategies': self.get_active_strategies(),
            'risk_per_trade': self.risk_per_trade * 100,  # Convert to percentage
            'min_confidence': self.min_confidence * 100
        }