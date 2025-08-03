import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st

def format_currency(amount, currency="USD"):
    """Format currency with proper symbol and decimal places"""
    if currency == "USD":
        return f"${amount:,.2f}"
    elif currency == "EUR":
        return f"€{amount:,.2f}"
    elif currency == "GBP":
        return f"£{amount:,.2f}"
    elif currency == "JPY":
        return f"¥{amount:,.0f}"
    else:
        return f"{amount:,.2f} {currency}"

def calculate_percentage_change(current, previous):
    """Calculate percentage change between two values"""
    if previous == 0:
        return 0
    return ((current - previous) / previous) * 100

def format_percentage(value, decimal_places=2):
    """Format percentage with proper symbol"""
    return f"{value:.{decimal_places}f}%"

def calculate_pip_value(symbol, lot_size=1.0):
    """Calculate pip value for a given symbol and lot size"""
    # Simplified pip value calculation
    pip_values = {
        "EURUSD": 10,
        "GBPUSD": 10,
        "AUDUSD": 10,
        "NZDUSD": 10,
        "USDCAD": 10,
        "USDCHF": 10,
        "USDJPY": 1000,  # JPY pairs
        "EURJPY": 1000,
        "GBPJPY": 1000,
        "EURGBP": 10
    }
    
    base_pip_value = pip_values.get(symbol, 10)
    return base_pip_value * lot_size

def calculate_position_size(account_balance, risk_percentage, stop_loss_pips, symbol):
    """Calculate optimal position size based on risk management"""
    risk_amount = account_balance * (risk_percentage / 100)
    pip_value = calculate_pip_value(symbol)
    position_size = risk_amount / (stop_loss_pips * pip_value)
    return round(position_size, 2)

def get_market_hours():
    """Get current market session information"""
    now = datetime.utcnow()
    hour = now.hour
    
    sessions = {
        "Sydney": (22, 7),
        "Tokyo": (0, 9),
        "London": (8, 17),
        "New York": (13, 22)
    }
    
    active_sessions = []
    for session, (start, end) in sessions.items():
        if start <= end:
            if start <= hour < end:
                active_sessions.append(session)
        else:  # Session spans midnight
            if hour >= start or hour < end:
                active_sessions.append(session)
    
    return active_sessions

def is_market_open():
    """Check if forex market is open"""
    now = datetime.utcnow()
    # Forex market is closed from Friday 22:00 UTC to Sunday 22:00 UTC
    if now.weekday() == 5:  # Saturday
        return False
    elif now.weekday() == 6:  # Sunday
        return now.hour >= 22
    elif now.weekday() == 4 and now.hour >= 22:  # Friday after 22:00
        return False
    else:
        return True

def calculate_spread_cost(symbol, volume, spread_pips):
    """Calculate spread cost for a trade"""
    pip_value = calculate_pip_value(symbol, volume)
    return spread_pips * pip_value

def format_duration(td):
    """Format timedelta object to readable string"""
    if isinstance(td, timedelta):
        days = td.days
        hours, remainder = divmod(td.seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        
        if days > 0:
            return f"{days}d {hours}h {minutes}m"
        elif hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    return str(td)

def get_symbol_info(symbol):
    """Get basic information about a currency pair"""
    symbol_info = {
        "EURUSD": {"base": "EUR", "quote": "USD", "pip_location": 4, "typical_spread": 1.5},
        "GBPUSD": {"base": "GBP", "quote": "USD", "pip_location": 4, "typical_spread": 2.0},
        "USDJPY": {"base": "USD", "quote": "JPY", "pip_location": 2, "typical_spread": 1.5},
        "USDCHF": {"base": "USD", "quote": "CHF", "pip_location": 4, "typical_spread": 2.0},
        "AUDUSD": {"base": "AUD", "quote": "USD", "pip_location": 4, "typical_spread": 2.5},
        "USDCAD": {"base": "USD", "quote": "CAD", "pip_location": 4, "typical_spread": 2.0},
        "NZDUSD": {"base": "NZD", "quote": "USD", "pip_location": 4, "typical_spread": 3.0},
        "EURGBP": {"base": "EUR", "quote": "GBP", "pip_location": 4, "typical_spread": 2.5},
        "EURJPY": {"base": "EUR", "quote": "JPY", "pip_location": 2, "typical_spread": 2.0},
        "GBPJPY": {"base": "GBP", "quote": "JPY", "pip_location": 2, "typical_spread": 3.0}
    }
    
    return symbol_info.get(symbol, {"base": symbol[:3], "quote": symbol[3:], "pip_location": 4, "typical_spread": 2.0})

def validate_trade_parameters(symbol, volume, account_balance):
    """Validate trade parameters before execution"""
    errors = []
    
    # Check volume
    if volume <= 0:
        errors.append("Volume must be greater than 0")
    if volume > 10:  # Max 10 lots for demo
        errors.append("Maximum volume is 10 lots")
    
    # Check symbol
    valid_symbols = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD", "EURGBP", "EURJPY", "GBPJPY"]
    if symbol not in valid_symbols:
        errors.append("Invalid currency pair")
    
    # Check account balance
    if account_balance <= 0:
        errors.append("Insufficient account balance")
    
    return errors

def calculate_margin_level(equity, used_margin):
    """Calculate margin level percentage"""
    if used_margin == 0:
        return float('inf')
    return (equity / used_margin) * 100

def risk_warning():
    """Display risk warning"""
    st.warning("""
    ⚠️ **Risk Warning**: 
    This is a demo trading simulator for educational purposes only. 
    Forex trading involves substantial risk of loss and is not suitable for all investors. 
    Past performance is not indicative of future results.
    """)

def get_economic_calendar_events():
    """Get upcoming economic events (simplified)"""
    # This would typically connect to an economic calendar API
    # For demo purposes, return sample events
    events = [
        {"time": "10:30", "currency": "USD", "event": "Non-Farm Payrolls", "impact": "High"},
        {"time": "14:00", "currency": "EUR", "event": "ECB Interest Rate", "impact": "High"},
        {"time": "08:30", "currency": "GBP", "event": "GDP Growth", "impact": "Medium"},
        {"time": "23:50", "currency": "JPY", "event": "Bank of Japan Meeting", "impact": "High"}
    ]
    
    return events

def calculate_lot_value(symbol, lot_size):
    """Calculate the value of a lot in account currency"""
    # Simplified calculation - in reality this depends on account currency
    contract_sizes = {
        "EURUSD": 100000,
        "GBPUSD": 100000, 
        "USDJPY": 100000,
        "USDCHF": 100000,
        "AUDUSD": 100000,
        "USDCAD": 100000,
        "NZDUSD": 100000,
        "EURGBP": 100000,
        "EURJPY": 100000,
        "GBPJPY": 100000
    }
    
    contract_size = contract_sizes.get(symbol, 100000)
    return lot_size * contract_size

def get_correlation_matrix(symbols, data_dict):
    """Calculate correlation matrix for given symbols"""
    if not data_dict or len(data_dict) < 2:
        return None
    
    # Create DataFrame with close prices
    price_data = pd.DataFrame()
    for symbol, df in data_dict.items():
        if not df.empty:
            price_data[symbol] = df['close']
    
    if price_data.empty:
        return None
    
    # Calculate correlation matrix
    correlation_matrix = price_data.corr()
    return correlation_matrix.values, list(correlation_matrix.columns)

@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_cached_market_data(symbol, timeframe, days):
    """Cache market data to improve performance"""
    # This would be used with the MT5 connector
    # For now, just return the cache key info
    return f"cache_key_{symbol}_{timeframe}_{days}"

def format_trade_summary(trade):
    """Format trade information for display"""
    duration = format_duration(trade.get('duration', timedelta(0)))
    profit_color = "🟢" if trade['profit'] > 0 else "🔴"
    
    return f"""
    {profit_color} **{trade['symbol']}** - {trade['type']}
    📊 Volume: {trade['volume']} lots
    💰 Profit: {format_currency(trade['profit'])}
    ⏱️ Duration: {duration}
    📈 Entry: {trade['open_price']:.5f} → Exit: {trade['close_price']:.5f}
    """

def export_data_to_csv(data, filename):
    """Export data to CSV format"""
    if isinstance(data, list):
        df = pd.DataFrame(data)
    elif isinstance(data, pd.DataFrame):
        df = data
    else:
        return None
    
    return df.to_csv(index=False)

def generate_whatsapp_share_message(symbol, current_price, price_change_pct, portfolio_balance=None, prediction=None):
    """Generate a formatted message for WhatsApp sharing"""
    
    # Price movement emoji
    if price_change_pct > 0:
        trend_emoji = "📈"
        trend_text = "UP"
    elif price_change_pct < 0:
        trend_emoji = "📉"
        trend_text = "DOWN"
    else:
        trend_emoji = "➡️"
        trend_text = "FLAT"
    
    # Build the message
    message = f"🔥 Forex Trading Update 🔥\n\n"
    message += f"💱 {symbol}: {current_price:.5f}\n"
    message += f"{trend_emoji} Change: {price_change_pct:+.2f}% {trend_text}\n\n"
    
    # Add portfolio info if provided
    if portfolio_balance:
        message += f"💼 Portfolio: {format_currency(portfolio_balance)}\n"
    
    # Add prediction if provided
    if prediction:
        pred_trend = "📈 BULLISH" if prediction > current_price else "📉 BEARISH"
        message += f"🤖 ML Prediction: {pred_trend}\n"
        message += f"Target: {prediction:.5f}\n\n"
    
    message += f"⚡ Trading with Forex Simulator\n"
    message += f"🚀 Real-time analysis & predictions"
    
    return message

def create_whatsapp_share_url(message):
    """Create a WhatsApp share URL with the message"""
    import urllib.parse
    encoded_message = urllib.parse.quote(message)
    return f"https://wa.me/?text={encoded_message}"

def create_whatsapp_share_button(message, button_text="Share on WhatsApp"):
    """Create a WhatsApp share button with JavaScript"""
    import urllib.parse
    encoded_message = urllib.parse.quote(message)
    whatsapp_url = f"https://wa.me/?text={encoded_message}"
    
    button_html = f"""
    <div style="margin: 10px 0;">
        <a href="{whatsapp_url}" target="_blank" style="
            display: inline-block;
            background-color: #25D366;
            color: white;
            padding: 10px 20px;
            text-decoration: none;
            border-radius: 5px;
            font-weight: bold;
            font-size: 14px;
            transition: background-color 0.3s;
        " onmouseover="this.style.backgroundColor='#128C7E'" 
           onmouseout="this.style.backgroundColor='#25D366'">
            📱 {button_text}
        </a>
    </div>
    """
    return button_html
