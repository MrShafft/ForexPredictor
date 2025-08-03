# Forex Trading Simulator

## Overview

This is a comprehensive Forex trading simulation platform built with Streamlit that provides real-time market data analysis, technical indicators, machine learning predictions, portfolio management, and automated trading capabilities. The application connects to MetaTrader 5 (MT5) for live market data and includes sophisticated trading tools for risk management, performance tracking, and automated order placement when market entry points are detected.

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
- **Automated Trading**: AI-powered system that detects market entry points and places orders automatically
- **Multiple Strategies**: SMA crossover, RSI oversold/overbought, MACD signals, and support/resistance breakouts
- **Risk Management**: Configurable risk per trade with automatic position sizing and stop-loss placement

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

## Recent Changes (August 2025)

### Automated Trading System Implementation
- **Date**: August 3, 2025
- **Feature Added**: Complete automated trading system with entry point detection
- **Components**:
  - `trading/auto_trader.py`: Core automated trading engine with multiple strategies
  - Auto Trading page in main navigation with full control interface
  - Real-time signal detection and trade execution capabilities
  - Configurable risk management and strategy selection
  - Auto trading log with trade history and performance tracking

### WhatsApp Sharing Improvements
- **Issue Fixed**: React error with HTML button hover events
- **Solution**: Simplified HTML buttons without JavaScript hover effects
- **Result**: Reliable cross-browser WhatsApp sharing functionality

### User Request Fulfillment
- **Request**: "Place orders for me when you see an entry point of the market"
- **Implementation**: Full automated trading system with 4 strategies, configurable risk settings, and manual/automatic execution options
- **Status**: Complete - system can now automatically detect and execute trades based on technical analysis

### Authentication System Implementation
- **Date**: August 3, 2025
- **Request**: "set up aunthentication"
- **Components**:
  - `auth/authentication.py`: Complete user authentication system with registration, login, session management
  - User profile management with password changes and profile updates
  - Account security features: login attempt limits, account locking, session expiration
  - Integrated user profiles accessible via "Profile" navigation tab
- **Features**:
  - Secure password hashing using SHA-256
  - Session-based authentication with 24-hour expiration
  - User registration with email and full name
  - Profile management and password change functionality
  - Account lockout after 5 failed login attempts (30-minute lockout)
  - Session cleanup for expired sessions
- **Status**: Complete - full authentication system protecting the trading simulator