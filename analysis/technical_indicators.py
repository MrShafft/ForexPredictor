import pandas as pd
import numpy as np
try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False
    talib = None
import warnings
warnings.filterwarnings('ignore')

class TechnicalIndicators:
    def __init__(self, data):
        """
        Initialize with OHLCV data
        Expected columns: open, high, low, close, volume
        """
        self.data = data.copy()
        self.high = data['high'].values
        self.low = data['low'].values
        self.close = data['close'].values
        self.open = data['open'].values
        self.volume = data.get('tick_volume', data.get('volume', pd.Series([1000]*len(data)))).values
    
    def sma(self, period=20):
        """Simple Moving Average"""
        try:
            if TALIB_AVAILABLE:
                return talib.SMA(self.close, timeperiod=period)
            else:
                # Fallback calculation if talib not available
                return pd.Series(self.close).rolling(window=period).mean().values
        except Exception:
            # Fallback calculation if talib fails
            return pd.Series(self.close).rolling(window=period).mean().values
    
    def ema(self, period=20):
        """Exponential Moving Average"""
        try:
            if TALIB_AVAILABLE:
                return talib.EMA(self.close, timeperiod=period)
            else:
                # Fallback calculation
                return pd.Series(self.close).ewm(span=period).mean().values
        except Exception:
            # Fallback calculation
            return pd.Series(self.close).ewm(span=period).mean().values
    
    def rsi(self, period=14):
        """Relative Strength Index"""
        try:
            if TALIB_AVAILABLE:
                return talib.RSI(self.close, timeperiod=period)
            else:
                # Fallback calculation
                delta = pd.Series(self.close).diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
                rs = gain / loss
                return (100 - (100 / (1 + rs))).values
        except Exception:
            # Fallback calculation
            delta = pd.Series(self.close).diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            return (100 - (100 / (1 + rs))).values
    
    def macd(self, fast_period=12, slow_period=26, signal_period=9):
        """MACD - Moving Average Convergence Divergence"""
        try:
            if TALIB_AVAILABLE:
                macd_line, macd_signal, macd_histogram = talib.MACD(
                    self.close, fastperiod=fast_period, slowperiod=slow_period, signalperiod=signal_period
                )
                return macd_line, macd_signal, macd_histogram
            else:
                # Fallback calculation
                close_series = pd.Series(self.close)
                ema_fast = close_series.ewm(span=fast_period).mean()
                ema_slow = close_series.ewm(span=slow_period).mean()
                macd_line = (ema_fast - ema_slow).values
                macd_signal = pd.Series(macd_line).ewm(span=signal_period).mean().values
                macd_histogram = macd_line - macd_signal
                return macd_line, macd_signal, macd_histogram
        except Exception:
            # Fallback calculation
            close_series = pd.Series(self.close)
            ema_fast = close_series.ewm(span=fast_period).mean()
            ema_slow = close_series.ewm(span=slow_period).mean()
            macd_line = (ema_fast - ema_slow).values
            macd_signal = pd.Series(macd_line).ewm(span=signal_period).mean().values
            macd_histogram = macd_line - macd_signal
            return macd_line, macd_signal, macd_histogram
    
    def bollinger_bands(self, period=20, std_dev=2):
        """Bollinger Bands"""
        try:
            if TALIB_AVAILABLE:
                upper, middle, lower = talib.BBANDS(
                    self.close, timeperiod=period, nbdevup=std_dev, nbdevdn=std_dev, matype=0
                )
                return upper, middle, lower
            else:
                # Fallback calculation
                close_series = pd.Series(self.close)
                sma = close_series.rolling(window=period).mean()
                std = close_series.rolling(window=period).std()
                upper = (sma + (std * std_dev)).values
                lower = (sma - (std * std_dev)).values
                return upper, sma.values, lower
        except Exception:
            # Fallback calculation
            close_series = pd.Series(self.close)
            sma = close_series.rolling(window=period).mean()
            std = close_series.rolling(window=period).std()
            upper = (sma + (std * std_dev)).values
            lower = (sma - (std * std_dev)).values
            return upper, sma.values, lower
    
    def stochastic(self, k_period=14, d_period=3):
        """Stochastic Oscillator"""
        try:
            slowk, slowd = talib.STOCH(
                self.high, self.low, self.close,
                fastk_period=k_period, slowk_period=d_period, slowk_matype=0,
                slowd_period=d_period, slowd_matype=0
            )
            return slowk, slowd
        except Exception:
            # Fallback calculation
            lowest_low = pd.Series(self.low).rolling(window=k_period).min()
            highest_high = pd.Series(self.high).rolling(window=k_period).max()
            k_percent = 100 * ((pd.Series(self.close) - lowest_low) / (highest_high - lowest_low))
            d_percent = k_percent.rolling(window=d_period).mean()
            return k_percent.values, d_percent.values
    
    def atr(self, period=14):
        """Average True Range"""
        try:
            return talib.ATR(self.high, self.low, self.close, timeperiod=period)
        except Exception:
            # Fallback calculation
            high_series = pd.Series(self.high)
            low_series = pd.Series(self.low)
            close_series = pd.Series(self.close)
            
            tr1 = high_series - low_series
            tr2 = abs(high_series - close_series.shift())
            tr3 = abs(low_series - close_series.shift())
            
            true_range = pd.DataFrame({'tr1': tr1, 'tr2': tr2, 'tr3': tr3}).max(axis=1)
            return true_range.rolling(window=period).mean().values
    
    def williams_r(self, period=14):
        """Williams %R"""
        try:
            return talib.WILLR(self.high, self.low, self.close, timeperiod=period)
        except Exception:
            # Fallback calculation
            highest_high = pd.Series(self.high).rolling(window=period).max()
            lowest_low = pd.Series(self.low).rolling(window=period).min()
            williams_r = -100 * ((highest_high - pd.Series(self.close)) / (highest_high - lowest_low))
            return williams_r.values
    
    def cci(self, period=20):
        """Commodity Channel Index"""
        try:
            return talib.CCI(self.high, self.low, self.close, timeperiod=period)
        except Exception:
            # Fallback calculation
            typical_price = (pd.Series(self.high) + pd.Series(self.low) + pd.Series(self.close)) / 3
            sma_tp = typical_price.rolling(window=period).mean()
            mad = typical_price.rolling(window=period).apply(lambda x: np.mean(np.abs(x - x.mean())))
            cci = (typical_price - sma_tp) / (0.015 * mad)
            return cci.values
    
    def adx(self, period=14):
        """Average Directional Index"""
        try:
            return talib.ADX(self.high, self.low, self.close, timeperiod=period)
        except Exception:
            # Simplified fallback calculation
            high_series = pd.Series(self.high)
            low_series = pd.Series(self.low)
            close_series = pd.Series(self.close)
            
            plus_dm = high_series.diff()
            minus_dm = -low_series.diff()
            
            plus_dm[plus_dm < 0] = 0
            minus_dm[minus_dm < 0] = 0
            
            tr = self.atr(1)  # True range for 1 period
            plus_di = 100 * (plus_dm.rolling(window=period).mean() / tr)
            minus_di = 100 * (minus_dm.rolling(window=period).mean() / tr)
            
            dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
            adx = dx.rolling(window=period).mean()
            
            return adx.values
    
    def get_all_indicators(self):
        """Get a comprehensive set of technical indicators"""
        indicators = {}
        
        try:
            indicators['sma_20'] = self.sma(20)
            indicators['ema_20'] = self.ema(20)
            indicators['rsi'] = self.rsi()
            
            macd_line, macd_signal, macd_hist = self.macd()
            indicators['macd_line'] = macd_line
            indicators['macd_signal'] = macd_signal
            indicators['macd_histogram'] = macd_hist
            
            bb_upper, bb_middle, bb_lower = self.bollinger_bands()
            indicators['bb_upper'] = bb_upper
            indicators['bb_middle'] = bb_middle
            indicators['bb_lower'] = bb_lower
            
            stoch_k, stoch_d = self.stochastic()
            indicators['stoch_k'] = stoch_k
            indicators['stoch_d'] = stoch_d
            
            indicators['atr'] = self.atr()
            indicators['williams_r'] = self.williams_r()
            indicators['cci'] = self.cci()
            indicators['adx'] = self.adx()
            
        except Exception as e:
            print(f"Error calculating indicators: {e}")
        
        return indicators
    
    def get_trading_signals(self):
        """Generate basic trading signals based on technical indicators"""
        signals = {
            'buy_signals': [],
            'sell_signals': [],
            'neutral_signals': []
        }
        
        try:
            # RSI signals
            rsi = self.rsi()
            if rsi[-1] < 30:
                signals['buy_signals'].append("RSI Oversold")
            elif rsi[-1] > 70:
                signals['sell_signals'].append("RSI Overbought")
            
            # MACD signals
            macd_line, macd_signal, _ = self.macd()
            if len(macd_line) > 1 and len(macd_signal) > 1:
                if macd_line[-1] > macd_signal[-1] and macd_line[-2] <= macd_signal[-2]:
                    signals['buy_signals'].append("MACD Bullish Crossover")
                elif macd_line[-1] < macd_signal[-1] and macd_line[-2] >= macd_signal[-2]:
                    signals['sell_signals'].append("MACD Bearish Crossover")
            
            # Moving Average signals
            sma_20 = self.sma(20)
            if len(sma_20) > 0 and self.close[-1] > sma_20[-1]:
                signals['buy_signals'].append("Price Above SMA(20)")
            elif len(sma_20) > 0 and self.close[-1] < sma_20[-1]:
                signals['sell_signals'].append("Price Below SMA(20)")
            
            # Bollinger Bands signals
            bb_upper, bb_middle, bb_lower = self.bollinger_bands()
            if len(bb_lower) > 0 and self.close[-1] < bb_lower[-1]:
                signals['buy_signals'].append("Price Below Lower Bollinger Band")
            elif len(bb_upper) > 0 and self.close[-1] > bb_upper[-1]:
                signals['sell_signals'].append("Price Above Upper Bollinger Band")
            
        except Exception as e:
            print(f"Error generating signals: {e}")
        
        return signals
