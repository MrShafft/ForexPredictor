# Forex Trading Simulator

## Overview

This is a comprehensive Forex trading simulation platform built with Streamlit that provides real-time market data analysis, technical indicators, machine learning predictions, and portfolio management capabilities. The application connects to MetaTrader 5 (MT5) for live market data and includes sophisticated trading tools for risk management and performance tracking.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Streamlit Framework**: Web-based interface with real-time updates and interactive components
- **Plotly Visualization**: Advanced charting capabilities for candlestick charts, technical indicators, and performance metrics
- **Session State Management**: Persistent data storage across user interactions for portfolio and connection states

### Backend Architecture
- **Modular Design**: Separated into distinct modules for data connectivity, analysis, trading, and utilities
- **Object-Oriented Structure**: Class-based architecture for maintainable and extensible code
- **Real-time Data Processing**: Live market data integration with technical analysis capabilities

### Data Management
- **MetaTrader 5 Integration**: Direct connection to MT5 terminal for real-time forex data
- **Pandas DataFrames**: Primary data structure for market data manipulation and analysis
- **Session-based Storage**: In-memory data persistence using Streamlit's session state

### Analysis Engine
- **Technical Indicators**: TA-Lib integration with fallback calculations for reliability
- **Machine Learning**: Scikit-learn based predictive models using Random Forest and Linear Regression
- **Feature Engineering**: Automated creation of technical features including moving averages, RSI, MACD, and volatility metrics

### Trading System
- **Portfolio Management**: Complete position tracking with margin calculations and risk management
- **Position Sizing**: Automated calculation based on risk percentage and account balance
- **Trade Execution Simulation**: Virtual trading environment with realistic margin requirements

### Utility Components
- **Chart Utilities**: Reusable plotting functions with customizable themes and indicators
- **Helper Functions**: Currency formatting, percentage calculations, and risk management tools

## External Dependencies

### Market Data
- **MetaTrader 5**: Primary data source for real-time forex quotes and historical data
- **TA-Lib**: Technical analysis library for indicator calculations

### Machine Learning
- **Scikit-learn**: Machine learning framework for predictive modeling
- **NumPy/Pandas**: Data manipulation and numerical computing

### Visualization
- **Plotly**: Interactive charting library for financial data visualization
- **Streamlit**: Web application framework with built-in UI components

### Development Environment
- **Python 3.x**: Core runtime environment
- **Environment Variables**: MT5_PATH configuration for MetaTrader 5 installation path