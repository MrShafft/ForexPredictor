import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import uuid

class Portfolio:
    def __init__(self, initial_balance=10000):
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.equity = initial_balance
        self.margin = 0
        self.positions = []
        self.trade_history = []
        self.equity_history = [{'timestamp': datetime.now(), 'equity': initial_balance}]
        
        # Trading parameters
        self.leverage = 100  # 1:100 leverage
        self.margin_requirement = 0.01  # 1% margin requirement
        
    def get_balance(self):
        """Get current account balance"""
        return self.balance
    
    def get_equity(self):
        """Get current equity (balance + unrealized P&L)"""
        unrealized_pnl = sum([pos.get('unrealized_pnl', 0) for pos in self.positions])
        return self.balance + unrealized_pnl
    
    def get_margin(self):
        """Get used margin"""
        return sum([pos.get('margin', 0) for pos in self.positions])
    
    def get_free_margin(self):
        """Get free margin available for trading"""
        return self.get_equity() - self.get_margin()
    
    def calculate_margin_required(self, symbol, volume):
        """Calculate margin required for a position"""
        # Simplified margin calculation
        # In real trading, this would depend on symbol specifications
        contract_size = 100000  # Standard lot size
        margin_required = (volume * contract_size) / self.leverage
        return margin_required
    
    def can_open_position(self, symbol, volume):
        """Check if there's enough margin to open a position"""
        required_margin = self.calculate_margin_required(symbol, volume)
        return self.get_free_margin() >= required_margin
    
    def open_position(self, symbol, position_type, volume, price):
        """Open a new trading position"""
        if not self.can_open_position(symbol, volume):
            return False
        
        margin_required = self.calculate_margin_required(symbol, volume)
        
        position = {
            'id': str(uuid.uuid4()),
            'symbol': symbol,
            'type': position_type,  # 'BUY' or 'SELL'
            'volume': volume,
            'open_price': price,
            'open_time': datetime.now(),
            'margin': margin_required,
            'unrealized_pnl': 0,
            'status': 'open'
        }
        
        self.positions.append(position)
        self.margin += margin_required
        
        # Update equity history
        self.equity_history.append({
            'timestamp': datetime.now(),
            'equity': self.get_equity()
        })
        
        return True
    
    def close_position(self, position_index, close_price=None):
        """Close a position"""
        if position_index >= len(self.positions):
            return False
        
        position = self.positions[position_index]
        
        if close_price is None:
            # Use current open price as close price for demo
            close_price = position['open_price']
        
        # Calculate profit/loss
        profit = self.calculate_profit(position, close_price)
        
        # Update balance
        self.balance += profit
        
        # Free up margin
        self.margin -= position['margin']
        
        # Add to trade history
        trade_record = {
            'id': position['id'],
            'symbol': position['symbol'],
            'type': position['type'],
            'volume': position['volume'],
            'open_price': position['open_price'],
            'close_price': close_price,
            'open_time': position['open_time'],
            'close_time': datetime.now(),
            'profit': profit,
            'duration': datetime.now() - position['open_time']
        }
        
        self.trade_history.append(trade_record)
        
        # Remove position
        self.positions.pop(position_index)
        
        # Update equity history
        self.equity_history.append({
            'timestamp': datetime.now(),
            'equity': self.get_equity()
        })
        
        return True
    
    def calculate_profit(self, position, current_price):
        """Calculate profit/loss for a position"""
        contract_size = 100000  # Standard lot size
        point_value = 10  # USD per pip for major pairs (simplified)
        
        if position['type'] == 'BUY':
            profit = (current_price - position['open_price']) * position['volume'] * contract_size
        else:  # SELL
            profit = (position['open_price'] - current_price) * position['volume'] * contract_size
        
        return profit
    
    def update_positions(self, current_prices):
        """Update unrealized P&L for all positions"""
        for position in self.positions:
            symbol = position['symbol']
            if symbol in current_prices:
                current_price = current_prices[symbol]
                position['unrealized_pnl'] = self.calculate_profit(position, current_price)
    
    def get_positions(self):
        """Get all open positions"""
        return self.positions.copy()
    
    def get_trade_history(self):
        """Get trading history"""
        return self.trade_history.copy()
    
    def get_equity_curve(self):
        """Get equity curve data"""
        return self.equity_history.copy()
    
    def get_performance_stats(self):
        """Calculate performance statistics"""
        if not self.trade_history:
            return {
                'total_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'best_trade': 0,
                'worst_trade': 0,
                'avg_trade': 0
            }
        
        profits = [trade['profit'] for trade in self.trade_history]
        winning_trades = [p for p in profits if p > 0]
        
        return {
            'total_trades': len(self.trade_history),
            'win_rate': len(winning_trades) / len(self.trade_history),
            'total_pnl': sum(profits),
            'best_trade': max(profits),
            'worst_trade': min(profits),
            'avg_trade': np.mean(profits)
        }
    
    def get_monthly_performance(self):
        """Get monthly performance breakdown"""
        if not self.trade_history:
            return []
        
        monthly_data = {}
        
        for trade in self.trade_history:
            month_key = trade['close_time'].strftime('%Y-%m')
            if month_key not in monthly_data:
                monthly_data[month_key] = {
                    'month': month_key,
                    'pnl': 0,
                    'trades': 0
                }
            
            monthly_data[month_key]['pnl'] += trade['profit']
            monthly_data[month_key]['trades'] += 1
        
        return list(monthly_data.values())
    
    def get_risk_metrics(self):
        """Calculate risk metrics"""
        if not self.equity_history or len(self.equity_history) < 2:
            return {
                'max_drawdown': 0,
                'sharpe_ratio': 0,
                'profit_factor': 0
            }
        
        # Calculate returns from equity curve
        equity_values = [entry['equity'] for entry in self.equity_history]
        returns = np.diff(equity_values) / equity_values[:-1]
        
        # Max Drawdown
        peak = np.maximum.accumulate(equity_values)
        drawdown = (equity_values - peak) / peak
        max_drawdown = np.min(drawdown)
        
        # Sharpe Ratio (simplified)
        if len(returns) > 1 and np.std(returns) > 0:
            sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252)  # Annualized
        else:
            sharpe_ratio = 0
        
        # Profit Factor
        if self.trade_history:
            profits = [trade['profit'] for trade in self.trade_history]
            gross_profit = sum([p for p in profits if p > 0])
            gross_loss = abs(sum([p for p in profits if p < 0]))
            profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        else:
            profit_factor = 0
        
        return {
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'profit_factor': profit_factor
        }
    
    def reset_portfolio(self):
        """Reset portfolio to initial state"""
        self.balance = self.initial_balance
        self.equity = self.initial_balance
        self.margin = 0
        self.positions = []
        self.trade_history = []
        self.equity_history = [{'timestamp': datetime.now(), 'equity': self.initial_balance}]
