import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

class ChartUtils:
    def __init__(self):
        self.colors = {
            'bullish': '#00ff88',
            'bearish': '#ff4444',
            'volume': '#888888',
            'ma': '#ff8800',
            'background': '#1e1e1e',
            'grid': '#333333',
            'text': '#ffffff'
        }
    
    def create_candlestick_chart(self, df, symbol, height=600):
        """Create an interactive candlestick chart"""
        fig = go.Figure()
        
        # Candlestick chart
        fig.add_trace(go.Candlestick(
            x=df.index,
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name=symbol,
            increasing_line_color=self.colors['bullish'],
            decreasing_line_color=self.colors['bearish'],
            increasing_fillcolor=self.colors['bullish'],
            decreasing_fillcolor=self.colors['bearish']
        ))
        
        # Customize layout
        fig.update_layout(
            title=f'{symbol} - Candlestick Chart',
            xaxis_title='Time',
            yaxis_title='Price',
            height=height,
            xaxis_rangeslider_visible=False,
            showlegend=True,
            hovermode='x unified'
        )
        
        # Update x-axis
        fig.update_xaxes(
            gridcolor=self.colors['grid'],
            showgrid=True,
            rangeslider_visible=False
        )
        
        # Update y-axis
        fig.update_yaxes(
            gridcolor=self.colors['grid'],
            showgrid=True,
            side='right'
        )
        
        return fig
    
    def create_volume_chart(self, df):
        """Create a volume chart"""
        fig = go.Figure()
        
        # Volume bars
        colors = ['green' if close >= open else 'red' 
                 for close, open in zip(df['close'], df['open'])]
        
        fig.add_trace(go.Bar(
            x=df.index,
            y=df.get('tick_volume', df.get('volume', [1000]*len(df))),
            marker_color=colors,
            name='Volume',
            opacity=0.7
        ))
        
        fig.update_layout(
            title='Volume',
            xaxis_title='Time',
            yaxis_title='Volume',
            height=200,
            showlegend=False
        )
        
        return fig
    
    def create_indicator_subplot(self, df, indicators, symbol):
        """Create a chart with multiple indicator subplots"""
        # Count number of indicators for subplot calculation
        indicator_count = len([k for k in indicators.keys() if indicators[k] is not None])
        
        if indicator_count == 0:
            return self.create_candlestick_chart(df, symbol)
        
        # Create subplots
        subplot_titles = [symbol] + list(indicators.keys())
        fig = make_subplots(
            rows=1 + indicator_count,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.02,
            subplot_titles=subplot_titles,
            row_heights=[0.6] + [0.4/indicator_count] * indicator_count
        )
        
        # Main candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=df.index,
                open=df['open'],
                high=df['high'],
                low=df['low'],
                close=df['close'],
                name=symbol,
                increasing_line_color=self.colors['bullish'],
                decreasing_line_color=self.colors['bearish']
            ),
            row=1, col=1
        )
        
        # Add indicators
        row = 2
        for indicator_name, indicator_data in indicators.items():
            if indicator_data is not None:
                fig.add_trace(
                    go.Scatter(
                        x=df.index,
                        y=indicator_data,
                        mode='lines',
                        name=indicator_name,
                        line=dict(width=2)
                    ),
                    row=row, col=1
                )
                row += 1
        
        fig.update_layout(
            height=600 + (indicator_count * 150),
            showlegend=True,
            xaxis_rangeslider_visible=False
        )
        
        return fig
    
    def create_comparison_chart(self, data_dict):
        """Create a chart comparing multiple symbols or timeframes"""
        fig = go.Figure()
        
        colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57']
        
        for i, (name, df) in enumerate(data_dict.items()):
            # Normalize prices to percentage change from first value
            normalized_prices = (df['close'] / df['close'].iloc[0] - 1) * 100
            
            fig.add_trace(go.Scatter(
                x=df.index,
                y=normalized_prices,
                mode='lines',
                name=name,
                line=dict(color=colors[i % len(colors)], width=2)
            ))
        
        fig.update_layout(
            title='Symbol Comparison (% Change)',
            xaxis_title='Time',
            yaxis_title='Percentage Change (%)',
            height=500,
            showlegend=True,
            hovermode='x unified'
        )
        
        # Add zero line
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        
        return fig
    
    def create_heatmap(self, correlation_matrix, symbols):
        """Create a correlation heatmap"""
        fig = go.Figure(data=go.Heatmap(
            z=correlation_matrix,
            x=symbols,
            y=symbols,
            colorscale='RdYlBu',
            zmid=0,
            text=correlation_matrix,
            texttemplate="%{text:.2f}",
            textfont={"size": 10},
            hoverongaps=False
        ))
        
        fig.update_layout(
            title='Symbol Correlation Matrix',
            height=500,
            width=500
        )
        
        return fig
    
    def create_performance_chart(self, portfolio_data):
        """Create portfolio performance chart"""
        fig = go.Figure()
        
        # Equity curve
        fig.add_trace(go.Scatter(
            x=[entry['timestamp'] for entry in portfolio_data],
            y=[entry['equity'] for entry in portfolio_data],
            mode='lines',
            name='Equity',
            line=dict(color='green', width=3),
            fill='tonexty'
        ))
        
        # Add starting balance line
        start_balance = portfolio_data[0]['equity'] if portfolio_data else 10000
        fig.add_hline(
            y=start_balance,
            line_dash="dash",
            line_color="gray",
            annotation_text="Starting Balance"
        )
        
        fig.update_layout(
            title='Portfolio Performance',
            xaxis_title='Time',
            yaxis_title='Equity (USD)',
            height=400,
            showlegend=True
        )
        
        return fig
    
    def create_drawdown_chart(self, equity_data):
        """Create drawdown chart"""
        if not equity_data:
            return go.Figure()
        
        equity_values = [entry['equity'] for entry in equity_data]
        timestamps = [entry['timestamp'] for entry in equity_data]
        
        # Calculate drawdown
        peak = np.maximum.accumulate(equity_values)
        drawdown = (np.array(equity_values) - peak) / peak * 100
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=timestamps,
            y=drawdown,
            mode='lines',
            name='Drawdown',
            line=dict(color='red', width=2),
            fill='tonexty',
            fillcolor='rgba(255, 0, 0, 0.3)'
        ))
        
        fig.update_layout(
            title='Portfolio Drawdown',
            xaxis_title='Time',
            yaxis_title='Drawdown (%)',
            height=300,
            showlegend=False
        )
        
        # Add zero line
        fig.add_hline(y=0, line_color="black", line_width=1)
        
        return fig
    
    def add_support_resistance(self, fig, df, window=20):
        """Add support and resistance levels to chart"""
        # Calculate support and resistance levels
        highs = df['high'].rolling(window=window).max()
        lows = df['low'].rolling(window=window).min()
        
        # Add resistance level
        fig.add_trace(go.Scatter(
            x=df.index,
            y=highs,
            mode='lines',
            name='Resistance',
            line=dict(color='red', dash='dash', width=1),
            opacity=0.7
        ))
        
        # Add support level
        fig.add_trace(go.Scatter(
            x=df.index,
            y=lows,
            mode='lines',
            name='Support',
            line=dict(color='green', dash='dash', width=1),
            opacity=0.7
        ))
        
        return fig
    
    def add_fibonacci_retracement(self, fig, df, start_idx, end_idx):
        """Add Fibonacci retracement levels"""
        if start_idx >= len(df) or end_idx >= len(df):
            return fig
        
        high_price = df['high'].iloc[start_idx:end_idx+1].max()
        low_price = df['low'].iloc[start_idx:end_idx+1].min()
        
        diff = high_price - low_price
        
        # Fibonacci levels
        levels = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1]
        colors = ['gray', 'blue', 'green', 'orange', 'red', 'purple', 'black']
        
        for level, color in zip(levels, colors):
            price_level = high_price - (diff * level)
            fig.add_hline(
                y=price_level,
                line_dash="dot",
                line_color=color,
                annotation_text=f"Fib {level:.1%}: {price_level:.5f}"
            )
        
        return fig
