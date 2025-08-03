import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# Import authentication
from auth.authentication import require_authentication, show_user_profile

# Import custom modules
from data.mt5_connector import MT5Connector
from analysis.technical_indicators import TechnicalIndicators
from analysis.ml_predictions import MLPredictor
from trading.portfolio import Portfolio
from trading.auto_trader import AutoTrader
from utils.charts import ChartUtils
from utils.helpers import format_currency, calculate_percentage_change, generate_whatsapp_share_message, create_whatsapp_share_button

# Page configuration
st.set_page_config(
    page_title="Forex Trading Simulator",
    page_icon="💹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Authentication check
authenticated, username, auth_system = require_authentication()

if not authenticated:
    st.stop()

# Welcome message
st.sidebar.success(f"Welcome, {username}!")

# Initialize session state
if 'mt5_connector' not in st.session_state:
    st.session_state.mt5_connector = MT5Connector()
    
if 'portfolio' not in st.session_state:
    st.session_state.portfolio = Portfolio()

# Initialize auto trader
if 'auto_trader' not in st.session_state:
    st.session_state.auto_trader = AutoTrader(st.session_state.portfolio, st.session_state.mt5_connector)
    
# Initialize auto trading log
if 'auto_trading_log' not in st.session_state:
    st.session_state.auto_trading_log = []

if 'selected_symbol' not in st.session_state:
    st.session_state.selected_symbol = "EURUSD"

if 'selected_timeframe' not in st.session_state:
    st.session_state.selected_timeframe = "1H"

# Sidebar
st.sidebar.title("🔧 Trading Controls")

# MT5 Connection Status
mt5_status = st.session_state.mt5_connector.check_connection()
if mt5_status:
    st.sidebar.success("✅ MT5 Connected")
else:
    st.sidebar.error("❌ MT5 Disconnected")
    if st.sidebar.button("Reconnect MT5"):
        st.session_state.mt5_connector.connect()
        st.rerun()

# Symbol Selection
symbols = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD", "EURGBP", "EURJPY", "GBPJPY"]
selected_symbol = st.sidebar.selectbox("Currency Pair", symbols, index=symbols.index(st.session_state.selected_symbol))
st.session_state.selected_symbol = selected_symbol

# Timeframe Selection
timeframes = {
    "1M": "1 Minute",
    "5M": "5 Minutes", 
    "15M": "15 Minutes",
    "1H": "1 Hour",
    "4H": "4 Hours",
    "1D": "1 Day"
}
selected_timeframe = st.sidebar.selectbox("Timeframe", list(timeframes.keys()), 
                                        index=list(timeframes.keys()).index(st.session_state.selected_timeframe))
st.session_state.selected_timeframe = selected_timeframe

# Data Range
data_range = st.sidebar.slider("Data Range (Days)", 1, 30, 7)

# Navigation
page = st.sidebar.radio("Navigation", ["📊 Charts & Analysis", "🤖 ML Predictions", "🤖 Auto Trading", "💼 Portfolio", "📈 Performance", "👤 Profile"])

# Quick Share Section in Sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("📱 Quick Share")
# Get current data for sharing
try:
    df = st.session_state.mt5_connector.get_rates(st.session_state.selected_symbol, st.session_state.selected_timeframe, 7)
    if df is not None and not df.empty:
        current_price = df['close'].iloc[-1]
        prev_price = df['close'].iloc[-2] if len(df) > 1 else current_price
        price_change_pct = ((current_price - prev_price) / prev_price) * 100 if prev_price != 0 else 0
        portfolio_balance = st.session_state.portfolio.get_equity()
        
        quick_message = generate_whatsapp_share_message(
            st.session_state.selected_symbol, 
            current_price, 
            price_change_pct, 
            portfolio_balance=portfolio_balance
        )
        quick_button = create_whatsapp_share_button(quick_message, "Share Analysis")
        st.sidebar.markdown(quick_button, unsafe_allow_html=True)
except Exception as e:
    st.sidebar.error("Unable to generate share content")

# Main Content
st.title("💹 Forex Trading Simulator")

if page == "📊 Charts & Analysis":
    st.header(f"Chart Analysis - {selected_symbol}")
    
    # Get data
    with st.spinner("Fetching market data..."):
        df = st.session_state.mt5_connector.get_rates(selected_symbol, selected_timeframe, data_range)
    
    if df is not None and not df.empty:
        # Display current price info
        current_price = df['close'].iloc[-1]
        prev_price = df['close'].iloc[-2] if len(df) > 1 else current_price
        price_change = current_price - prev_price
        price_change_pct = (price_change / prev_price) * 100 if prev_price != 0 else 0
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Current Price", f"{current_price:.5f}")
        with col2:
            st.metric("Change", f"{price_change:+.5f}", f"{price_change_pct:+.2f}%")
        with col3:
            st.metric("High", f"{df['high'].max():.5f}")
        with col4:
            st.metric("Low", f"{df['low'].min():.5f}")
        
        # Technical Indicators
        indicators = TechnicalIndicators(df)
        
        # Chart options
        st.subheader("📈 Interactive Chart")
        col1, col2 = st.columns(2)
        with col1:
            show_sma = st.checkbox("Simple Moving Average (20)", True)
            show_rsi = st.checkbox("RSI", True)
        with col2:
            show_ema = st.checkbox("Exponential Moving Average (20)", True)
            show_macd = st.checkbox("MACD", True)
        
        # Create chart
        chart_utils = ChartUtils()
        fig = chart_utils.create_candlestick_chart(df, selected_symbol)
        
        # Add indicators
        if show_sma:
            sma_data = indicators.sma(20)
            if sma_data is not None:
                fig.add_trace(go.Scatter(
                    x=df.index, y=sma_data,
                    name="SMA(20)", line=dict(color="orange", width=2)
                ))
        
        if show_ema:
            ema_data = indicators.ema(20)
            if ema_data is not None:
                fig.add_trace(go.Scatter(
                    x=df.index, y=ema_data,
                    name="EMA(20)", line=dict(color="purple", width=2)
                ))
        
        # Add subplots for RSI and MACD
        if show_rsi or show_macd:
            rows = 2 if (show_rsi and show_macd) else 1
            subplot_fig = make_subplots(
                rows=2 + rows, cols=1,
                shared_xaxes=True,
                vertical_spacing=0.03,
                row_heights=[0.7] + [0.15] * (1 + rows),
                subplot_titles=(['Price'] + (['RSI'] if show_rsi else []) + (['MACD'] if show_macd else []))
            )
            
            # Add main chart traces
            for trace in fig.data:
                subplot_fig.add_trace(trace, row=1, col=1)
            
            current_row = 2
            
            if show_rsi:
                rsi_data = indicators.rsi()
                if rsi_data is not None:
                    subplot_fig.add_trace(go.Scatter(
                        x=df.index, y=rsi_data,
                        name="RSI", line=dict(color="green")
                    ), row=current_row, col=1)
                    subplot_fig.add_hline(y=70, line_dash="dash", line_color="red", row=current_row, col=1)
                    subplot_fig.add_hline(y=30, line_dash="dash", line_color="green", row=current_row, col=1)
                    current_row += 1
            
            if show_macd:
                macd_line, macd_signal, macd_histogram = indicators.macd()
                if all(x is not None for x in [macd_line, macd_signal, macd_histogram]):
                    subplot_fig.add_trace(go.Scatter(
                        x=df.index, y=macd_line,
                        name="MACD", line=dict(color="blue")
                    ), row=current_row, col=1)
                    subplot_fig.add_trace(go.Scatter(
                        x=df.index, y=macd_signal,
                        name="Signal", line=dict(color="red")
                    ), row=current_row, col=1)
                    subplot_fig.add_trace(go.Bar(
                        x=df.index, y=macd_histogram,
                        name="Histogram", marker_color="gray"
                    ), row=current_row, col=1)
            
            subplot_fig.update_layout(height=800, showlegend=True)
            st.plotly_chart(subplot_fig, use_container_width=True)
        else:
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)
        
        # Trading Actions
        st.subheader("💰 Quick Trade")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            trade_amount = st.number_input("Trade Amount (Lots)", min_value=0.01, max_value=10.0, value=0.1, step=0.01)
        
        with col2:
            if st.button("🟢 BUY", use_container_width=True):
                success = st.session_state.portfolio.open_position(
                    selected_symbol, "BUY", trade_amount, current_price
                )
                if success:
                    st.success(f"Opened BUY position: {trade_amount} lots of {selected_symbol}")
                else:
                    st.error("Failed to open position. Check your balance.")
        
        with col3:
            if st.button("🔴 SELL", use_container_width=True):
                success = st.session_state.portfolio.open_position(
                    selected_symbol, "SELL", trade_amount, current_price
                )
                if success:
                    st.success(f"Opened SELL position: {trade_amount} lots of {selected_symbol}")
                else:
                    st.error("Failed to open position. Check your balance.")
        
        # WhatsApp Share Section
        st.subheader("📱 Share Analysis")
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.write("Share your trading analysis with friends and colleagues")
        
        with col2:
            portfolio_balance = st.session_state.portfolio.get_equity()
            whatsapp_message = generate_whatsapp_share_message(
                selected_symbol, 
                current_price, 
                price_change_pct, 
                portfolio_balance=portfolio_balance
            )
            whatsapp_button = create_whatsapp_share_button(whatsapp_message, "Share Analysis")
            st.markdown(whatsapp_button, unsafe_allow_html=True)
        
    else:
        st.error("Failed to fetch market data. Please check your MT5 connection.")

elif page == "🤖 ML Predictions":
    st.header(f"ML Price Predictions - {selected_symbol}")
    
    with st.spinner("Fetching data for predictions..."):
        df = st.session_state.mt5_connector.get_rates(selected_symbol, selected_timeframe, 30)
    
    if df is not None and not df.empty:
        predictor = MLPredictor()
        
        # Model selection
        model_type = st.selectbox("Prediction Model", ["Linear Regression", "Random Forest", "LSTM"])
        prediction_hours = st.slider("Prediction Horizon (Hours)", 1, 24, 6)
        
        if st.button("🔮 Generate Predictions"):
            with st.spinner("Training model and generating predictions..."):
                predictions = predictor.predict_prices(df, model_type, prediction_hours)
            
            if predictions is not None:
                # Display predictions
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("📊 Prediction Results")
                    current_price = df['close'].iloc[-1]
                    predicted_price = predictions[-1]
                    price_change = predicted_price - current_price
                    price_change_pct = (price_change / current_price) * 100
                    
                    st.metric("Current Price", f"{current_price:.5f}")
                    st.metric("Predicted Price", f"{predicted_price:.5f}", 
                             f"{price_change:+.5f} ({price_change_pct:+.2f}%)")
                
                with col2:
                    st.subheader("🎯 Trading Recommendation")
                    if price_change_pct > 0.1:
                        st.success("📈 BUY Signal - Price expected to rise")
                    elif price_change_pct < -0.1:
                        st.error("📉 SELL Signal - Price expected to fall")
                    else:
                        st.info("➡️ HOLD - Price expected to remain stable")
                
                # Prediction chart
                prediction_chart = predictor.create_prediction_chart(df, predictions, selected_symbol)
                st.plotly_chart(prediction_chart, use_container_width=True)
                
                # Model confidence
                confidence = predictor.get_model_confidence()
                st.subheader("🎯 Model Performance")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Accuracy", f"{confidence.get('accuracy', 0):.2%}")
                with col2:
                    st.metric("MAE", f"{confidence.get('mae', 0):.5f}")
                with col3:
                    st.metric("RMSE", f"{confidence.get('rmse', 0):.5f}")
                
                # WhatsApp Share for Predictions
                st.subheader("📱 Share Prediction")
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write("Share your ML prediction analysis with others")
                
                with col2:
                    portfolio_balance = st.session_state.portfolio.get_equity()
                    prediction_message = generate_whatsapp_share_message(
                        selected_symbol, 
                        current_price, 
                        price_change_pct, 
                        portfolio_balance=portfolio_balance,
                        prediction=predicted_price
                    )
                    prediction_button = create_whatsapp_share_button(prediction_message, "Share Prediction")
                    st.markdown(prediction_button, unsafe_allow_html=True)
            else:
                st.error("Failed to generate predictions. Not enough data available.")
    else:
        st.error("Failed to fetch market data for predictions.")

elif page == "🤖 Auto Trading":
    st.header("🤖 Automated Trading System")
    
    # Auto trading status
    auto_trader_status = st.session_state.auto_trader.get_status()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if auto_trader_status['is_active']:
            st.success("🟢 Auto Trading: ACTIVE")
        else:
            st.error("🔴 Auto Trading: INACTIVE")
    with col2:
        st.metric("Active Strategies", len(auto_trader_status['active_strategies']))
    with col3:
        st.metric("Risk per Trade", f"{auto_trader_status['risk_per_trade']:.1f}%")
    with col4:
        st.metric("Min Confidence", f"{auto_trader_status['min_confidence']:.0f}%")
    
    # Auto trading controls
    st.subheader("🎛️ Trading Controls")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🟢 Start Auto Trading", use_container_width=True, disabled=auto_trader_status['is_active']):
            st.session_state.auto_trader.start_auto_trading()
            st.success("Auto trading started!")
            st.rerun()
    
    with col2:
        if st.button("🔴 Stop Auto Trading", use_container_width=True, disabled=not auto_trader_status['is_active']):
            st.session_state.auto_trader.stop_auto_trading()
            st.warning("Auto trading stopped!")
            st.rerun()
    
    # Strategy configuration
    st.subheader("⚙️ Strategy Settings")
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Active Strategies:**")
        sma_crossover = st.checkbox("SMA Crossover", value=st.session_state.auto_trader.strategies['sma_crossover'])
        rsi_signal = st.checkbox("RSI Oversold/Overbought", value=st.session_state.auto_trader.strategies['rsi_oversold_overbought'])
        macd_signal = st.checkbox("MACD Signal", value=st.session_state.auto_trader.strategies['macd_signal'])
        breakout_signal = st.checkbox("Support/Resistance Breakout", value=st.session_state.auto_trader.strategies['support_resistance'])
        
        # Update strategies
        st.session_state.auto_trader.toggle_strategy('sma_crossover', sma_crossover)
        st.session_state.auto_trader.toggle_strategy('rsi_oversold_overbought', rsi_signal)
        st.session_state.auto_trader.toggle_strategy('macd_signal', macd_signal)
        st.session_state.auto_trader.toggle_strategy('support_resistance', breakout_signal)
    
    with col2:
        st.write("**Risk Management:**")
        risk_per_trade = st.slider("Risk per Trade (%)", 0.1, 5.0, auto_trader_status['risk_per_trade'], 0.1)
        min_confidence = st.slider("Minimum Confidence (%)", 50, 95, int(auto_trader_status['min_confidence']), 5)
        
        # Update risk settings
        st.session_state.auto_trader.set_risk_per_trade(risk_per_trade / 100)
        st.session_state.auto_trader.min_confidence = min_confidence / 100
    
    # Market analysis and signal detection
    st.subheader("🔍 Market Analysis & Signals")
    
    if st.button("🔍 Scan for Entry Points", use_container_width=True):
        with st.spinner("Analyzing market conditions..."):
            # Analyze current symbol
            signals = st.session_state.auto_trader.analyze_entry_points(
                selected_symbol, 
                selected_timeframe, 
                data_range
            )
            
            if signals:
                st.success(f"Found {len(signals)} potential entry point(s)!")
                
                for i, signal in enumerate(signals):
                    with st.expander(f"Signal {i+1}: {signal['strategy']} - {signal['signal']}", expanded=True):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.write(f"**Strategy:** {signal['strategy']}")
                            st.write(f"**Action:** {signal['signal']}")
                            st.write(f"**Confidence:** {signal['confidence']:.1%}")
                        
                        with col2:
                            st.write(f"**Entry Price:** {signal['entry_price']:.5f}")
                            st.write(f"**Stop Loss:** {signal['stop_loss']:.5f}")
                            st.write(f"**Take Profit:** {signal['take_profit']:.5f}")
                        
                        with col3:
                            position_size = st.session_state.auto_trader.calculate_position_size(
                                signal, 
                                st.session_state.portfolio.get_equity()
                            )
                            st.write(f"**Position Size:** {position_size} lots")
                            
                            # Manual execution button
                            if st.button(f"Execute {signal['signal']} Trade", key=f"execute_{i}"):
                                result = st.session_state.auto_trader.execute_trade(signal)
                                
                                if result['status'] == 'executed':
                                    st.success(f"Trade executed successfully!")
                                    st.session_state.auto_trading_log.append(result)
                                    st.rerun()
                                else:
                                    st.error(f"Trade failed: {result['reason']}")
                        
                        st.write(f"**Reason:** {signal['reason']}")
                        
                        # Auto-execute if auto trading is active and confidence is high enough
                        if (auto_trader_status['is_active'] and 
                            signal['confidence'] >= st.session_state.auto_trader.min_confidence):
                            
                            result = st.session_state.auto_trader.execute_trade(signal)
                            if result['status'] == 'executed':
                                st.session_state.auto_trading_log.append(result)
                                st.info(f"Auto-executed: {result['action']} {result['size']} lots at {result['price']:.5f}")
            else:
                st.info("No entry points detected at this time.")
    
    # Auto trading log
    st.subheader("📋 Auto Trading Log")
    
    if st.session_state.auto_trading_log:
        log_df = pd.DataFrame(st.session_state.auto_trading_log)
        log_df['timestamp'] = pd.to_datetime(log_df['timestamp'])
        log_df = log_df.sort_values('timestamp', ascending=False)
        
        # Display recent trades
        st.dataframe(log_df[['timestamp', 'symbol', 'action', 'size', 'price', 'strategy', 'status']], 
                    use_container_width=True)
        
        # Clear log button
        if st.button("🗑️ Clear Log"):
            st.session_state.auto_trading_log = []
            st.rerun()
    else:
        st.info("No auto trades executed yet.")
    
    # WhatsApp Share for Auto Trading
    st.subheader("📱 Share Auto Trading Status")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.write("Share your automated trading setup and recent performance")
    
    with col2:
        portfolio_balance = st.session_state.portfolio.get_equity()
        recent_trades = len(st.session_state.auto_trading_log)
        
        auto_trading_message = f"🤖 Auto Trading Report\n\n"
        auto_trading_message += f"📊 Portfolio: {format_currency(portfolio_balance)}\n"
        auto_trading_message += f"🎯 Status: {'ACTIVE' if auto_trader_status['is_active'] else 'INACTIVE'}\n"
        auto_trading_message += f"📈 Strategies: {len(auto_trader_status['active_strategies'])}\n"
        auto_trading_message += f"💼 Recent Trades: {recent_trades}\n"
        auto_trading_message += f"⚡ Risk/Trade: {auto_trader_status['risk_per_trade']:.1f}%\n\n"
        auto_trading_message += f"🚀 Powered by AI Trading Bot"
        
        auto_trading_button = create_whatsapp_share_button(auto_trading_message, "Share Auto Trading")
        st.markdown(auto_trading_button, unsafe_allow_html=True)

elif page == "💼 Portfolio":
    st.header("Portfolio Management")
    
    # Portfolio summary
    balance = st.session_state.portfolio.get_balance()
    equity = st.session_state.portfolio.get_equity()
    margin = st.session_state.portfolio.get_margin()
    free_margin = st.session_state.portfolio.get_free_margin()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Balance", format_currency(balance))
    with col2:
        st.metric("Equity", format_currency(equity))
    with col3:
        st.metric("Margin", format_currency(margin))
    with col4:
        st.metric("Free Margin", format_currency(free_margin))
    
    # Open positions
    st.subheader("📊 Open Positions")
    positions = st.session_state.portfolio.get_positions()
    
    if positions:
        positions_df = pd.DataFrame(positions)
        
        # Update positions with current prices
        for idx, position in enumerate(positions):
            current_data = st.session_state.mt5_connector.get_current_price(position['symbol'])
            if current_data:
                current_price = current_data['bid'] if position['type'] == 'SELL' else current_data['ask']
                positions_df.loc[idx, 'current_price'] = current_price
                positions_df.loc[idx, 'profit'] = st.session_state.portfolio.calculate_profit(position, current_price)
        
        # Display positions table
        st.dataframe(positions_df, use_container_width=True)
        
        # Close position functionality
        st.subheader("🔄 Close Positions")
        position_to_close = st.selectbox("Select Position to Close", 
                                       [f"{p['symbol']} - {p['type']} - {p['volume']}" for p in positions])
        
        if st.button("Close Selected Position"):
            position_idx = [f"{p['symbol']} - {p['type']} - {p['volume']}" for p in positions].index(position_to_close)
            success = st.session_state.portfolio.close_position(position_idx)
            if success:
                st.success("Position closed successfully!")
                st.rerun()
            else:
                st.error("Failed to close position.")
    else:
        st.info("No open positions. Start trading to see your positions here.")
    
    # Trade history
    st.subheader("📈 Trade History")
    history = st.session_state.portfolio.get_trade_history()
    
    if history:
        history_df = pd.DataFrame(history)
        st.dataframe(history_df, use_container_width=True)
        
        # Export functionality
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📥 Export Trade History"):
                csv = history_df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"trade_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        with col2:
            # Portfolio WhatsApp Share
            total_pnl = sum([trade['profit'] for trade in history])
            win_rate = len([t for t in history if t['profit'] > 0]) / len(history) * 100
            
            portfolio_message = f"💼 My Trading Portfolio Update\n\n"
            portfolio_message += f"💰 Current Balance: {format_currency(equity)}\n"
            portfolio_message += f"📊 Total Trades: {len(history)}\n"
            portfolio_message += f"🎯 Win Rate: {win_rate:.1f}%\n"
            portfolio_message += f"💵 Total P&L: {format_currency(total_pnl)}\n\n"
            portfolio_message += f"🚀 Trading with Forex Simulator"
            
            portfolio_button = create_whatsapp_share_button(portfolio_message, "Share Portfolio")
            st.markdown(portfolio_button, unsafe_allow_html=True)
    else:
        st.info("No trade history available.")

elif page == "📈 Performance":
    st.header("Performance Analytics")
    
    # Performance metrics
    portfolio_stats = st.session_state.portfolio.get_performance_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Trades", portfolio_stats.get('total_trades', 0))
    with col2:
        st.metric("Win Rate", f"{portfolio_stats.get('win_rate', 0):.1%}")
    with col3:
        st.metric("Total P&L", format_currency(portfolio_stats.get('total_pnl', 0)))
    with col4:
        st.metric("Best Trade", format_currency(portfolio_stats.get('best_trade', 0)))
    
    # Equity curve
    st.subheader("📊 Equity Curve")
    equity_data = st.session_state.portfolio.get_equity_curve()
    
    if equity_data:
        equity_df = pd.DataFrame(equity_data)
        equity_fig = go.Figure()
        equity_fig.add_trace(go.Scatter(
            x=equity_df['timestamp'],
            y=equity_df['equity'],
            mode='lines',
            name='Equity',
            line=dict(color='green', width=2)
        ))
        equity_fig.update_layout(
            title="Account Equity Over Time",
            xaxis_title="Time",
            yaxis_title="Equity (USD)",
            height=400
        )
        st.plotly_chart(equity_fig, use_container_width=True)
    else:
        st.info("Start trading to see your equity curve.")
    
    # Monthly performance
    st.subheader("📅 Monthly Performance")
    monthly_stats = st.session_state.portfolio.get_monthly_performance()
    
    if monthly_stats:
        monthly_df = pd.DataFrame(monthly_stats)
        
        monthly_fig = go.Figure()
        monthly_fig.add_trace(go.Bar(
            x=monthly_df['month'],
            y=monthly_df['pnl'],
            marker_color=['green' if x > 0 else 'red' for x in monthly_df['pnl']]
        ))
        monthly_fig.update_layout(
            title="Monthly P&L",
            xaxis_title="Month",
            yaxis_title="P&L (USD)",
            height=400
        )
        st.plotly_chart(monthly_fig, use_container_width=True)
    else:
        st.info("No monthly performance data available yet.")
    
    # Risk metrics
    st.subheader("⚠️ Risk Metrics")
    risk_metrics = st.session_state.portfolio.get_risk_metrics()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Max Drawdown", f"{risk_metrics.get('max_drawdown', 0):.1%}")
    with col2:
        st.metric("Sharpe Ratio", f"{risk_metrics.get('sharpe_ratio', 0):.2f}")
    with col3:
        st.metric("Profit Factor", f"{risk_metrics.get('profit_factor', 0):.2f}")

elif page == "👤 Profile":
    st.header("User Profile & Account Settings")
    show_user_profile(auth_system, username)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("💹 **Forex Trading Simulator**")
st.sidebar.markdown("*For educational purposes only*")
