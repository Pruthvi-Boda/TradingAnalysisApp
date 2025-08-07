"""
Trading Environment for Reinforcement Learning
Custom OpenAI Gym environment for training trading agents
"""

import gymnasium as gym
from gymnasium import spaces
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class TradingActions(Enum):
    HOLD = 0
    BUY = 1
    SELL = 2

class TradingEnvironment(gym.Env):
    """
    Custom Trading Environment for RL agents
    """
    
    def __init__(self, 
                 data: pd.DataFrame,
                 initial_balance: float = 10000,
                 transaction_fee: float = 0.001,
                 max_position_size: float = 0.1,
                 lookback_window: int = 60,
                 reward_scaling: float = 1.0):
        
        super(TradingEnvironment, self).__init__()
        
        self.data = data.copy()
        self.initial_balance = initial_balance
        self.transaction_fee = transaction_fee
        self.max_position_size = max_position_size
        self.lookback_window = lookback_window
        self.reward_scaling = reward_scaling
        
        # Remove NaN values and reset index
        self.data = self.data.dropna().reset_index(drop=True)
        
        # Define action space: Hold(0), Buy(1), Sell(2)
        self.action_space = spaces.Discrete(3)
        
        # Define observation space
        self.feature_columns = self._get_feature_columns()
        n_features = len(self.feature_columns)
        
        # Observation space includes:
        # - Technical indicators (normalized)
        # - Portfolio state (balance, position, unrealized PnL)
        # - Market state features
        obs_dim = n_features + 10  # +10 for portfolio and market state
        
        self.observation_space = spaces.Box(
            low=-np.inf, 
            high=np.inf, 
            shape=(obs_dim,), 
            dtype=np.float32
        )
        
        # Initialize episode variables
        self.reset()
    
    def _get_feature_columns(self) -> List[str]:
        """
        Get relevant feature columns for the observation space
        """
        feature_cols = []
        
        # Price features
        if 'Close' in self.data.columns:
            feature_cols.extend(['Open', 'High', 'Low', 'Close', 'Volume'])
        
        # Technical indicators
        technical_indicators = [
            'SMA_10', 'SMA_20', 'SMA_50', 'SMA_200',
            'EMA_12', 'EMA_26', 'MACD', 'MACD_signal', 'MACD_histogram',
            'RSI', 'BB_upper', 'BB_lower', 'BB_middle',
            'Volume_SMA', 'Volume_ratio', 'Price_change',
            'High_low_ratio', 'Close_open_ratio', 'Volatility'
        ]
        
        for indicator in technical_indicators:
            if indicator in self.data.columns:
                feature_cols.append(indicator)
        
        return feature_cols
    
    def reset(self) -> np.ndarray:
        """
        Reset the environment to initial state
        """
        self.current_step = self.lookback_window
        self.balance = self.initial_balance
        self.shares_held = 0
        self.total_profit = 0
        self.total_trades = 0
        self.winning_trades = 0
        self.max_drawdown = 0
        self.peak_portfolio_value = self.initial_balance
        
        # Transaction history
        self.trade_history = []
        self.portfolio_history = [self.initial_balance]
        
        return self._get_observation()
    
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, Dict]:
        """
        Execute one time step within the environment
        """
        current_price = self.data.iloc[self.current_step]['Close']
        
        # Execute action
        reward = self._execute_action(action, current_price)
        
        # Update step
        self.current_step += 1
        
        # Check if episode is done
        done = self.current_step >= len(self.data) - 1
        
        # Calculate portfolio metrics
        portfolio_value = self.balance + self.shares_held * current_price
        self.portfolio_history.append(portfolio_value)
        
        # Update max drawdown
        if portfolio_value > self.peak_portfolio_value:
            self.peak_portfolio_value = portfolio_value
        
        drawdown = (self.peak_portfolio_value - portfolio_value) / self.peak_portfolio_value
        self.max_drawdown = max(self.max_drawdown, drawdown)
        
        # Get next observation
        obs = self._get_observation()
        
        # Additional info
        info = {
            'balance': self.balance,
            'shares_held': self.shares_held,
            'portfolio_value': portfolio_value,
            'total_profit': portfolio_value - self.initial_balance,
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'win_rate': self.winning_trades / max(self.total_trades, 1),
            'max_drawdown': self.max_drawdown,
            'current_price': current_price
        }
        
        return obs, reward, done, info
    
    def _execute_action(self, action: int, current_price: float) -> float:
        """
        Execute trading action and return reward
        """
        reward = 0
        action_enum = TradingActions(action)
        
        if action_enum == TradingActions.BUY and self.balance > current_price:
            # Calculate maximum shares to buy
            max_shares = min(
                int(self.balance * self.max_position_size / current_price),
                int(self.balance / (current_price * (1 + self.transaction_fee)))
            )
            
            if max_shares > 0:
                cost = max_shares * current_price * (1 + self.transaction_fee)
                self.balance -= cost
                self.shares_held += max_shares
                
                self.trade_history.append({
                    'action': 'BUY',
                    'price': current_price,
                    'shares': max_shares,
                    'step': self.current_step
                })
                
                # Small positive reward for taking action
                reward = 0.01
        
        elif action_enum == TradingActions.SELL and self.shares_held > 0:
            # Sell all shares
            proceeds = self.shares_held * current_price * (1 - self.transaction_fee)
            
            # Calculate profit/loss
            if self.trade_history:
                last_buy = None
                for trade in reversed(self.trade_history):
                    if trade['action'] == 'BUY':
                        last_buy = trade
                        break
                
                if last_buy:
                    profit = proceeds - (last_buy['shares'] * last_buy['price'])
                    self.total_profit += profit
                    
                    if profit > 0:
                        self.winning_trades += 1
                        reward = profit / self.initial_balance * self.reward_scaling
                    else:
                        reward = profit / self.initial_balance * self.reward_scaling
            
            self.balance += proceeds
            self.shares_held = 0
            self.total_trades += 1
            
            self.trade_history.append({
                'action': 'SELL',
                'price': current_price,
                'shares': self.shares_held,
                'step': self.current_step
            })
        
        else:
            # HOLD action or invalid action
            # Small penalty for holding (encourage action)
            reward = -0.001
            
            # But reward if holding is profitable
            if self.shares_held > 0 and len(self.portfolio_history) > 1:
                current_value = self.balance + self.shares_held * current_price
                prev_value = self.portfolio_history[-1]
                if current_value > prev_value:
                    reward = (current_value - prev_value) / self.initial_balance * self.reward_scaling
        
        return reward
    
    def _get_observation(self) -> np.ndarray:
        """
        Get current observation (state)
        """
        if self.current_step >= len(self.data):
            self.current_step = len(self.data) - 1
        
        # Get technical indicators for current step
        current_data = self.data.iloc[max(0, self.current_step - self.lookback_window + 1):self.current_step + 1]
        
        # Extract features and normalize
        features = []
        
        for col in self.feature_columns:
            if col in current_data.columns:
                values = current_data[col].values
                if len(values) > 0:
                    # Use percentage change for price-based features
                    if col in ['Open', 'High', 'Low', 'Close']:
                        if len(values) > 1:
                            pct_change = (values[-1] - values[0]) / values[0]
                            features.append(pct_change)
                        else:
                            features.append(0.0)
                    else:
                        # Normalize other indicators
                        if np.std(values) != 0:
                            normalized = (values[-1] - np.mean(values)) / np.std(values)
                        else:
                            normalized = 0.0
                        features.append(normalized)
                else:
                    features.append(0.0)
        
        # Add portfolio state features
        current_price = self.data.iloc[self.current_step]['Close']
        portfolio_value = self.balance + self.shares_held * current_price
        
        portfolio_features = [
            self.balance / self.initial_balance,  # Normalized balance
            self.shares_held * current_price / self.initial_balance,  # Position value ratio
            portfolio_value / self.initial_balance,  # Total portfolio ratio
            self.total_profit / self.initial_balance,  # Profit ratio
            self.total_trades / 100,  # Trade frequency
            self.winning_trades / max(self.total_trades, 1),  # Win rate
            self.max_drawdown,  # Max drawdown
            len(self.portfolio_history) / 1000,  # Time in market
            1.0 if self.shares_held > 0 else 0.0,  # Position indicator
            min(self.current_step / len(self.data), 1.0)  # Progress through data
        ]
        
        features.extend(portfolio_features)
        
        return np.array(features, dtype=np.float32)
    
    def render(self, mode='human'):
        """
        Render the environment (optional)
        """
        current_price = self.data.iloc[self.current_step]['Close']
        portfolio_value = self.balance + self.shares_held * current_price
        profit = portfolio_value - self.initial_balance
        
        print(f"Step: {self.current_step}")
        print(f"Current Price: ${current_price:.2f}")
        print(f"Balance: ${self.balance:.2f}")
        print(f"Shares Held: {self.shares_held}")
        print(f"Portfolio Value: ${portfolio_value:.2f}")
        print(f"Total Profit: ${profit:.2f} ({profit/self.initial_balance*100:.2f}%)")
        print(f"Total Trades: {self.total_trades}")
        print(f"Win Rate: {self.winning_trades/max(self.total_trades, 1)*100:.1f}%")
        print(f"Max Drawdown: {self.max_drawdown*100:.2f}%")
        print("-" * 50)
    
    def get_portfolio_stats(self) -> Dict[str, float]:
        """
        Get comprehensive portfolio statistics
        """
        current_price = self.data.iloc[self.current_step]['Close']
        portfolio_value = self.balance + self.shares_held * current_price
        
        # Calculate returns
        returns = np.array(self.portfolio_history[1:]) / np.array(self.portfolio_history[:-1]) - 1
        
        # Calculate Sharpe ratio (assuming risk-free rate = 0)
        if len(returns) > 1 and np.std(returns) != 0:
            sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252)  # Annualized
        else:
            sharpe_ratio = 0.0
        
        # Calculate maximum consecutive losses
        consecutive_losses = 0
        max_consecutive_losses = 0
        for i in range(1, len(self.portfolio_history)):
            if self.portfolio_history[i] < self.portfolio_history[i-1]:
                consecutive_losses += 1
                max_consecutive_losses = max(max_consecutive_losses, consecutive_losses)
            else:
                consecutive_losses = 0
        
        return {
            'total_return': (portfolio_value - self.initial_balance) / self.initial_balance,
            'portfolio_value': portfolio_value,
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'win_rate': self.winning_trades / max(self.total_trades, 1),
            'max_drawdown': self.max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'max_consecutive_losses': max_consecutive_losses,
            'avg_return': np.mean(returns) if len(returns) > 0 else 0.0,
            'volatility': np.std(returns) if len(returns) > 1 else 0.0
        }
