"""
Reinforcement Learning Trading Agent
Uses various RL algorithms to train trading strategies
"""

import os
import pickle
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional, Union
import logging
from datetime import datetime
import matplotlib.pyplot as plt

# RL Libraries
from stable_baselines3 import PPO, A2C, DQN, SAC
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.vec_env import DummyVecEnv, SubprocVecEnv
from stable_baselines3.common.callbacks import BaseCallback, EvalCallback
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.evaluation import evaluate_policy

# Custom imports
from trading_environment import TradingEnvironment

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradingCallback(BaseCallback):
    """
    Custom callback for monitoring training progress
    """
    
    def __init__(self, eval_env, eval_freq=1000, verbose=0):
        super(TradingCallback, self).__init__(verbose)
        self.eval_env = eval_env
        self.eval_freq = eval_freq
        self.best_mean_reward = -np.inf
        
    def _on_step(self) -> bool:
        if self.n_calls % self.eval_freq == 0:
            # Evaluate the model
            mean_reward, std_reward = evaluate_policy(
                self.model, self.eval_env, n_eval_episodes=5
            )
            
            if self.verbose > 0:
                print(f"Eval num_timesteps={self.num_timesteps}, "
                      f"episode_reward={mean_reward:.2f} +/- {std_reward:.2f}")
            
            # Save best model
            if mean_reward > self.best_mean_reward:
                self.best_mean_reward = mean_reward
                if self.verbose > 0:
                    print("New best mean reward!")
                self.model.save("best_trading_model")
        
        return True

class RLTradingAgent:
    """
    Reinforcement Learning Trading Agent
    """
    
    def __init__(self, 
                 algorithm: str = "PPO",
                 policy: str = "MlpPolicy",
                 verbose: int = 1):
        
        self.algorithm = algorithm
        self.policy = policy
        self.verbose = verbose
        self.model = None
        self.training_env = None
        self.eval_env = None
        self.training_history = []
        
        # Available algorithms
        self.algorithms = {
            "PPO": PPO,
            "A2C": A2C,
            "DQN": DQN,
            "SAC": SAC
        }
        
        if algorithm not in self.algorithms:
            raise ValueError(f"Algorithm {algorithm} not supported. Choose from {list(self.algorithms.keys())}")
    
    def create_training_environment(self, 
                                   data: pd.DataFrame,
                                   initial_balance: float = 10000,
                                   transaction_fee: float = 0.001,
                                   max_position_size: float = 0.1,
                                   lookback_window: int = 60,
                                   n_envs: int = 1) -> None:
        """
        Create training environment(s)
        """
        def make_env():
            env = TradingEnvironment(
                data=data,
                initial_balance=initial_balance,
                transaction_fee=transaction_fee,
                max_position_size=max_position_size,
                lookback_window=lookback_window
            )
            return Monitor(env)
        
        if n_envs == 1:
            self.training_env = DummyVecEnv([make_env])
        else:
            # Use parallel environments for faster training
            self.training_env = SubprocVecEnv([make_env for _ in range(n_envs)])
        
        logger.info(f"Created training environment with {n_envs} parallel environments")
    
    def create_evaluation_environment(self, 
                                    data: pd.DataFrame,
                                    initial_balance: float = 10000,
                                    transaction_fee: float = 0.001,
                                    max_position_size: float = 0.1,
                                    lookback_window: int = 60) -> None:
        """
        Create evaluation environment
        """
        env = TradingEnvironment(
            data=data,
            initial_balance=initial_balance,
            transaction_fee=transaction_fee,
            max_position_size=max_position_size,
            lookback_window=lookback_window
        )
        self.eval_env = Monitor(env)
        logger.info("Created evaluation environment")
    
    def initialize_model(self, **kwargs) -> None:
        """
        Initialize the RL model
        """
        if self.training_env is None:
            raise ValueError("Training environment must be created first")
        
        # Default hyperparameters for different algorithms
        default_params = {
            "PPO": {
                "learning_rate": 3e-4,
                "n_steps": 2048,
                "batch_size": 64,
                "n_epochs": 10,
                "gamma": 0.99,
                "gae_lambda": 0.95,
                "clip_range": 0.2,
                "ent_coef": 0.01,
                "vf_coef": 0.5,
                "max_grad_norm": 0.5
            },
            "A2C": {
                "learning_rate": 7e-4,
                "n_steps": 5,
                "gamma": 0.99,
                "gae_lambda": 1.0,
                "ent_coef": 0.01,
                "vf_coef": 0.25,
                "max_grad_norm": 0.5
            },
            "DQN": {
                "learning_rate": 1e-4,
                "buffer_size": 50000,
                "learning_starts": 1000,
                "batch_size": 32,
                "tau": 1.0,
                "gamma": 0.99,
                "train_freq": 4,
                "gradient_steps": 1,
                "target_update_interval": 1000
            },
            "SAC": {
                "learning_rate": 3e-4,
                "buffer_size": 300000,
                "learning_starts": 100,
                "batch_size": 256,
                "tau": 0.005,
                "gamma": 0.99,
                "train_freq": 1,
                "gradient_steps": 1
            }
        }
        
        # Merge default parameters with user parameters
        params = default_params[self.algorithm].copy()
        params.update(kwargs)
        
        # Initialize model
        model_class = self.algorithms[self.algorithm]
        self.model = model_class(
            self.policy,
            self.training_env,
            verbose=self.verbose,
            **params
        )
        
        logger.info(f"Initialized {self.algorithm} model with parameters: {params}")
    
    def train(self, 
              total_timesteps: int = 100000,
              eval_freq: int = 5000,
              save_freq: int = 10000,
              model_name: str = "trading_model") -> None:
        """
        Train the RL agent
        """
        if self.model is None:
            raise ValueError("Model must be initialized first")
        
        # Create callbacks
        callbacks = []
        
        if self.eval_env is not None:
            eval_callback = EvalCallback(
                self.eval_env,
                best_model_save_path=f"./models/{model_name}_best",
                log_path=f"./logs/{model_name}",
                eval_freq=eval_freq,
                deterministic=True,
                render=False
            )
            callbacks.append(eval_callback)
        
        # Custom trading callback
        if self.eval_env is not None:
            trading_callback = TradingCallback(
                self.eval_env,
                eval_freq=eval_freq,
                verbose=self.verbose
            )
            callbacks.append(trading_callback)
        
        # Train the model
        logger.info(f"Starting training for {total_timesteps} timesteps...")
        start_time = datetime.now()
        
        self.model.learn(
            total_timesteps=total_timesteps,
            callback=callbacks,
            log_interval=100
        )
        
        training_time = datetime.now() - start_time
        logger.info(f"Training completed in {training_time}")
        
        # Save final model
        os.makedirs("models", exist_ok=True)
        self.model.save(f"models/{model_name}_final")
        
        logger.info(f"Model saved as {model_name}_final")
    
    def evaluate(self, 
                 data: pd.DataFrame,
                 n_episodes: int = 10,
                 render: bool = False) -> Dict[str, float]:
        """
        Evaluate the trained model
        """
        if self.model is None:
            raise ValueError("Model must be trained or loaded first")
        
        # Create evaluation environment
        eval_env = TradingEnvironment(data=data)
        
        results = []
        
        for episode in range(n_episodes):
            obs = eval_env.reset()
            done = False
            episode_reward = 0
            
            while not done:
                action, _ = self.model.predict(obs, deterministic=True)
                obs, reward, done, info = eval_env.step(action)
                episode_reward += reward
                
                if render and episode == 0:  # Render only first episode
                    eval_env.render()
            
            # Get final stats
            stats = eval_env.get_portfolio_stats()
            stats['episode_reward'] = episode_reward
            results.append(stats)
            
            logger.info(f"Episode {episode + 1}: Total Return = {stats['total_return']:.2%}, "
                       f"Trades = {stats['total_trades']}, Win Rate = {stats['win_rate']:.2%}")
        
        # Calculate average performance
        avg_results = {}
        for key in results[0].keys():
            avg_results[f'avg_{key}'] = np.mean([r[key] for r in results])
            avg_results[f'std_{key}'] = np.std([r[key] for r in results])
        
        return avg_results, results
    
    def predict(self, observation: np.ndarray, deterministic: bool = True) -> Tuple[int, Any]:
        """
        Make prediction using trained model
        """
        if self.model is None:
            raise ValueError("Model must be trained or loaded first")
        
        return self.model.predict(observation, deterministic=deterministic)
    
    def save_model(self, filepath: str) -> None:
        """
        Save the trained model
        """
        if self.model is None:
            raise ValueError("Model must be trained first")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.model.save(filepath)
        
        # Save additional metadata
        metadata = {
            'algorithm': self.algorithm,
            'policy': self.policy,
            'training_history': self.training_history
        }
        
        with open(f"{filepath}_metadata.pkl", 'wb') as f:
            pickle.dump(metadata, f)
        
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """
        Load a pre-trained model
        """
        if not os.path.exists(f"{filepath}.zip"):
            raise FileNotFoundError(f"Model file {filepath}.zip not found")
        
        model_class = self.algorithms[self.algorithm]
        self.model = model_class.load(filepath)
        
        # Load metadata if available
        metadata_path = f"{filepath}_metadata.pkl"
        if os.path.exists(metadata_path):
            with open(metadata_path, 'rb') as f:
                metadata = pickle.load(f)
            self.training_history = metadata.get('training_history', [])
        
        logger.info(f"Model loaded from {filepath}")
    
    def backtest(self, 
                 data: pd.DataFrame, 
                 initial_balance: float = 10000,
                 plot: bool = True) -> Dict[str, Any]:
        """
        Backtest the model on historical data
        """
        if self.model is None:
            raise ValueError("Model must be trained or loaded first")
        
        # Create environment for backtesting
        env = TradingEnvironment(
            data=data,
            initial_balance=initial_balance
        )
        
        obs = env.reset()
        done = False
        
        portfolio_values = []
        actions_taken = []
        prices = []
        dates = []
        
        while not done:
            action, _ = self.model.predict(obs, deterministic=True)
            obs, reward, done, info = env.step(action)
            
            portfolio_values.append(info['portfolio_value'])
            actions_taken.append(action)
            prices.append(info['current_price'])
            
            if hasattr(data.index, 'to_list'):
                dates.append(data.index[env.current_step - 1])
            else:
                dates.append(env.current_step)
        
        # Get final statistics
        final_stats = env.get_portfolio_stats()
        
        # Create backtest results
        backtest_results = {
            'portfolio_values': portfolio_values,
            'actions': actions_taken,
            'prices': prices,
            'dates': dates,
            'statistics': final_stats
        }
        
        # Plot results if requested
        if plot:
            self._plot_backtest_results(backtest_results)
        
        return backtest_results
    
    def _plot_backtest_results(self, results: Dict[str, Any]) -> None:
        """
        Plot backtest results
        """
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 10))
        
        dates = results['dates']
        
        # Plot portfolio value
        ax1.plot(dates, results['portfolio_values'], label='Portfolio Value', color='blue')
        ax1.set_title('Portfolio Performance')
        ax1.set_ylabel('Portfolio Value ($)')
        ax1.legend()
        ax1.grid(True)
        
        # Plot price and actions
        ax2.plot(dates, results['prices'], label='Price', color='black', alpha=0.7)
        
        # Mark buy and sell actions
        for i, action in enumerate(results['actions']):
            if action == 1:  # Buy
                ax2.scatter(dates[i], results['prices'][i], color='green', marker='^', s=50)
            elif action == 2:  # Sell
                ax2.scatter(dates[i], results['prices'][i], color='red', marker='v', s=50)
        
        ax2.set_title('Price and Trading Actions')
        ax2.set_ylabel('Price ($)')
        ax2.legend(['Price', 'Buy', 'Sell'])
        ax2.grid(True)
        
        # Plot action distribution
        action_counts = [results['actions'].count(i) for i in range(3)]
        ax3.bar(['Hold', 'Buy', 'Sell'], action_counts, color=['gray', 'green', 'red'])
        ax3.set_title('Action Distribution')
        ax3.set_ylabel('Count')
        
        plt.tight_layout()
        plt.savefig('backtest_results.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Print statistics
        stats = results['statistics']
        print("\n" + "="*50)
        print("BACKTEST RESULTS")
        print("="*50)
        print(f"Total Return: {stats['total_return']:.2%}")
        print(f"Total Trades: {stats['total_trades']}")
        print(f"Winning Trades: {stats['winning_trades']}")
        print(f"Win Rate: {stats['win_rate']:.2%}")
        print(f"Max Drawdown: {stats['max_drawdown']:.2%}")
        print(f"Sharpe Ratio: {stats['sharpe_ratio']:.3f}")
        print(f"Volatility: {stats['volatility']:.3f}")
        print("="*50)

# Example usage and testing
if __name__ == "__main__":
    # This would typically be run separately after data collection
    pass
