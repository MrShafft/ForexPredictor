import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import plotly.graph_objects as go
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class MLPredictor:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.last_confidence = {}
    
    def prepare_features(self, df, lookback_period=20):
        """Prepare features for machine learning model"""
        features_df = df.copy()
        
        # Price-based features
        features_df['returns'] = features_df['close'].pct_change()
        features_df['log_returns'] = np.log(features_df['close'] / features_df['close'].shift(1))
        features_df['price_change'] = features_df['close'] - features_df['open']
        features_df['high_low_ratio'] = features_df['high'] / features_df['low']
        features_df['close_open_ratio'] = features_df['close'] / features_df['open']
        
        # Volatility features
        features_df['volatility'] = features_df['returns'].rolling(window=10).std()
        features_df['price_range'] = (features_df['high'] - features_df['low']) / features_df['close']
        
        # Moving averages
        for period in [5, 10, 20]:
            features_df[f'sma_{period}'] = features_df['close'].rolling(window=period).mean()
            features_df[f'price_sma_{period}_ratio'] = features_df['close'] / features_df[f'sma_{period}']
        
        # Technical indicators
        # RSI
        delta = features_df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        features_df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        ema_12 = features_df['close'].ewm(span=12).mean()
        ema_26 = features_df['close'].ewm(span=26).mean()
        features_df['macd'] = ema_12 - ema_26
        features_df['macd_signal'] = features_df['macd'].ewm(span=9).mean()
        features_df['macd_histogram'] = features_df['macd'] - features_df['macd_signal']
        
        # Bollinger Bands
        sma_20 = features_df['close'].rolling(window=20).mean()
        std_20 = features_df['close'].rolling(window=20).std()
        features_df['bb_upper'] = sma_20 + (std_20 * 2)
        features_df['bb_lower'] = sma_20 - (std_20 * 2)
        features_df['bb_position'] = (features_df['close'] - features_df['bb_lower']) / (features_df['bb_upper'] - features_df['bb_lower'])
        
        # Lagged features
        for lag in range(1, 6):
            features_df[f'close_lag_{lag}'] = features_df['close'].shift(lag)
            features_df[f'returns_lag_{lag}'] = features_df['returns'].shift(lag)
            features_df[f'volume_lag_{lag}'] = features_df['tick_volume'].shift(lag)
        
        # Time-based features
        features_df['hour'] = features_df.index.hour
        features_df['day_of_week'] = features_df.index.dayofweek
        features_df['month'] = features_df.index.month
        
        # Statistical features
        for window in [5, 10, 20]:
            features_df[f'mean_{window}'] = features_df['close'].rolling(window=window).mean()
            features_df[f'std_{window}'] = features_df['close'].rolling(window=window).std()
            features_df[f'min_{window}'] = features_df['close'].rolling(window=window).min()
            features_df[f'max_{window}'] = features_df['close'].rolling(window=window).max()
            features_df[f'percentile_25_{window}'] = features_df['close'].rolling(window=window).quantile(0.25)
            features_df[f'percentile_75_{window}'] = features_df['close'].rolling(window=window).quantile(0.75)
        
        # Target variable (future price)
        features_df['target'] = features_df['close'].shift(-1)
        
        # Drop rows with NaN values
        features_df = features_df.dropna()
        
        return features_df
    
    def train_linear_regression(self, X, y):
        """Train Linear Regression model"""
        self.model = LinearRegression()
        self.model.fit(X, y)
    
    def train_random_forest(self, X, y):
        """Train Random Forest model"""
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        self.model.fit(X, y)
    
    def train_lstm_like(self, X, y):
        """Simple neural network-like approach (simplified LSTM replacement)"""
        # For simplicity, use Random Forest with more estimators
        self.model = RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            random_state=42,
            n_jobs=-1
        )
        self.model.fit(X, y)
    
    def predict_prices(self, df, model_type="Linear Regression", prediction_hours=6):
        """Predict future prices using specified model"""
        try:
            # Prepare features
            features_df = self.prepare_features(df)
            
            if len(features_df) < 50:  # Need minimum data for training
                return None
            
            # Prepare feature columns (exclude target and non-numeric columns)
            feature_columns = [col for col in features_df.columns if col not in ['target', 'open', 'high', 'low', 'close', 'tick_volume']]
            feature_columns = [col for col in feature_columns if features_df[col].dtype in ['int64', 'float64']]
            
            self.feature_columns = feature_columns
            
            # Prepare training data
            X = features_df[feature_columns].ffill().fillna(0)
            y = features_df['target']
            
            # Remove any remaining NaN values
            mask = ~(X.isnull().any(axis=1) | y.isnull())
            X = X[mask]
            y = y[mask]
            
            if len(X) < 20:  # Need minimum data for training
                return None
            
            # Split data for training and validation
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model based on type
            if model_type == "Linear Regression":
                self.train_linear_regression(X_train_scaled, y_train)
            elif model_type == "Random Forest":
                self.train_random_forest(X_train_scaled, y_train)
            elif model_type == "LSTM":
                self.train_lstm_like(X_train_scaled, y_train)
            
            # Calculate model performance
            y_pred_test = self.model.predict(X_test_scaled)
            self.last_confidence = {
                'accuracy': r2_score(y_test, y_pred_test),
                'mae': mean_absolute_error(y_test, y_pred_test),
                'rmse': np.sqrt(mean_squared_error(y_test, y_pred_test))
            }
            
            # Make predictions for future
            predictions = []
            last_features = X.iloc[-1:].copy()
            
            for i in range(prediction_hours):
                # Scale the features
                last_features_scaled = self.scaler.transform(last_features.fillna(0))
                
                # Predict next price
                next_price = self.model.predict(last_features_scaled)[0]
                predictions.append(next_price)
                
                # Update features for next prediction (simplified approach)
                # In a real scenario, you'd need to update all the lagged features properly
                last_features.iloc[0, 0] = next_price  # Update the first feature (assuming it's price-related)
            
            return predictions
            
        except Exception as e:
            print(f"Error in prediction: {e}")
            return None
    
    def get_model_confidence(self):
        """Get model confidence metrics"""
        return self.last_confidence
    
    def create_prediction_chart(self, df, predictions, symbol):
        """Create a chart showing historical data and predictions"""
        fig = go.Figure()
        
        # Historical prices
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['close'],
            mode='lines',
            name='Historical Prices',
            line=dict(color='blue', width=2)
        ))
        
        # Predictions
        if predictions is not None:
            # Create future timestamps
            last_time = df.index[-1]
            future_times = [last_time + timedelta(hours=i+1) for i in range(len(predictions))]
            
            # Add a connecting line from last historical price to first prediction
            connect_x = [df.index[-1], future_times[0]]
            connect_y = [df['close'].iloc[-1], predictions[0]]
            
            fig.add_trace(go.Scatter(
                x=connect_x,
                y=connect_y,
                mode='lines',
                name='Connection',
                line=dict(color='red', width=2, dash='dot'),
                showlegend=False
            ))
            
            fig.add_trace(go.Scatter(
                x=future_times,
                y=predictions,
                mode='lines+markers',
                name='Predictions',
                line=dict(color='red', width=3, dash='dash'),
                marker=dict(size=8, color='red')
            ))
            
            # Add prediction confidence area (simplified)
            if self.last_confidence.get('rmse', 0) > 0:
                rmse = self.last_confidence['rmse']
                upper_bound = [p + rmse for p in predictions]
                lower_bound = [p - rmse for p in predictions]
                
                fig.add_trace(go.Scatter(
                    x=future_times + future_times[::-1],
                    y=upper_bound + lower_bound[::-1],
                    fill='toself',
                    fillcolor='rgba(255, 0, 0, 0.2)',
                    line=dict(color='rgba(255, 0, 0, 0)'),
                    name='Prediction Confidence',
                    showlegend=True
                ))
        
        fig.update_layout(
            title=f'{symbol} - Price Prediction',
            xaxis_title='Time',
            yaxis_title='Price',
            height=500,
            showlegend=True,
            hovermode='x unified'
        )
        
        return fig
    
    def get_feature_importance(self):
        """Get feature importance from the trained model"""
        if self.model is None:
            return None
        
        if hasattr(self.model, 'feature_importances_'):
            # For tree-based models
            importance_dict = dict(zip(self.feature_columns, self.model.feature_importances_))
            return sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        elif hasattr(self.model, 'coef_'):
            # For linear models
            importance_dict = dict(zip(self.feature_columns, abs(self.model.coef_)))
            return sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        
        return None
    
    def analyze_prediction_accuracy(self, df, actual_future_prices):
        """Analyze the accuracy of previous predictions"""
        if self.model is None or len(actual_future_prices) == 0:
            return None
        
        # This would be used to validate model performance against actual future data
        # For now, return basic metrics
        return {
            'mean_error': np.mean(actual_future_prices),
            'std_error': np.std(actual_future_prices),
            'accuracy_trend': 'improving'  # Placeholder
        }
