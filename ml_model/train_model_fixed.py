"""
Main Training Script for RL Trading Agent
Orchestrates data collection, model training, and evaluation
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
import argparse
import json

# Custom imports
from utils.tradingview_data import TradingViewDataFetcher
from ml_model.rl_agent import RLTradingAgent
from ml_model.trading_environment import TradingEnvironment

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradingModelTrainer:
    """
    Main class for training trading models
    """
    
    def __init__(self, config_path: str = None):
        self.config = self._load_config(config_path) if config_path else self._default_config()
        self.data_fetcher = TradingViewDataFetcher()
        self.agent = None
        
    def _default_config(self) -> dict:
        """
        Default configuration for training
        """
        return {
            "data": {
                "symbols": ["AAPL", "GOOGL", "MSFT", "TSLA", "NVDA", "AMZN", "META"],
                "period": "2y",
                "interval": "1d",
                "train_split": 0.8,
                "validation_split": 0.1
            },
            "model": {
                "algorithm": "PPO",
                "policy": "MlpPolicy",
                "total_timesteps": 200000,
                "eval_freq": 10000,
                "n_envs": 4
            },
            "environment": {
                "initial_balance": 10000,
                "transaction_fee": 0.001,
                "max_position_size": 0.2,
                "lookback_window": 60,
                "reward_scaling": 1.0
            },
            "training": {
                "learning_rate": 3e-4,
                "batch_size": 64,
                "n_epochs": 10,
                "gamma": 0.99,
                "gae_lambda": 0.95,
                "clip_range": 0.2,
                "ent_coef": 0.01,
                "vf_coef": 0.5
            }
        }
    
    def _load_config(self, config_path: str) -> dict:
        """
        Load configuration from JSON file
        """
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def collect_data(self) -> dict:
        """
        Collect and prepare training data
        """
        logger.info("Starting data collection...")
        
        symbols = self.config["data"]["symbols"]
        period = self.config["data"]["period"]
        
        # Collect data for all symbols
        all_data = self.data_fetcher.get_multiple_symbols(symbols, period)
        
        if not all_data:
            raise ValueError("No data collected. Check your symbols and internet connection.")
        
        # Create combined dataset (you can also train on individual symbols)
        combined_data = None
        
        for symbol, data in all_data.items():
            if data is not None and not data.empty:
                data['Symbol'] = symbol
                if combined_data is None:
                    combined_data = data.copy()
                else:
                    combined_data = pd.concat([combined_data, data], ignore_index=True)
        
        if combined_data is None:
            raise ValueError("No valid data found")
        
        logger.info(f"Collected {len(combined_data)} total data points across {len(all_data)} symbols")
        
        # Split data
        train_split = self.config["data"]["train_split"]
        val_split = self.config["data"]["validation_split"]
        
        n_train = int(len(combined_data) * train_split)
        n_val = int(len(combined_data) * val_split)
        
        train_data = combined_data[:n_train].copy()
        val_data = combined_data[n_train:n_train + n_val].copy()
        test_data = combined_data[n_train + n_val:].copy()
        
        logger.info(f"Split data: Train={len(train_data)}, Val={len(val_data)}, Test={len(test_data)}")
        
        # Save data
        os.makedirs("../data", exist_ok=True)
        train_data.to_csv("../data/train_data.csv", index=False)
        val_data.to_csv("../data/val_data.csv", index=False)
        test_data.to_csv("../data/test_data.csv", index=False)
        combined_data.to_csv("../data/combined_data.csv", index=False)
        
        return {
            "train": train_data,
            "validation": val_data,
            "test": test_data,
            "combined": combined_data
        }
    
    def train_model(self, data: dict) -> RLTradingAgent:
        """
        Train the RL model
        """
        logger.info("Starting model training...")
        
        # Initialize agent
        self.agent = RLTradingAgent(
            algorithm=self.config["model"]["algorithm"],
            policy=self.config["model"]["policy"],
            verbose=1
        )
        
        # Create training environment
        self.agent.create_training_environment(
            data=data["train"],
            initial_balance=self.config["environment"]["initial_balance"],
            transaction_fee=self.config["environment"]["transaction_fee"],
            max_position_size=self.config["environment"]["max_position_size"],
            lookback_window=self.config["environment"]["lookback_window"],
            n_envs=self.config["model"]["n_envs"]
        )
        
        # Create evaluation environment
        if len(data["validation"]) > 0:
            self.agent.create_evaluation_environment(
                data=data["validation"],
                initial_balance=self.config["environment"]["initial_balance"],
                transaction_fee=self.config["environment"]["transaction_fee"],
                max_position_size=self.config["environment"]["max_position_size"],
                lookback_window=self.config["environment"]["lookback_window"]
            )
        
        # Initialize model with hyperparameters
        model_params = self.config["training"].copy()
        self.agent.initialize_model(**model_params)
        
        # Train the model
        self.agent.train(
            total_timesteps=self.config["model"]["total_timesteps"],
            eval_freq=self.config["model"]["eval_freq"],
            model_name="profitable_trading_model"
        )
        
        logger.info("Model training completed!")
        return self.agent
    
    def evaluate_model(self, data: dict) -> dict:
        """
        Evaluate the trained model
        """
        if self.agent is None:
            raise ValueError("Model must be trained first")
        
        logger.info("Evaluating model...")
        
        results = {}
        
        # Evaluate on validation data
        if len(data["validation"]) > 0:
            logger.info("Evaluating on validation data...")
            val_results, val_episodes = self.agent.evaluate(
                data["validation"], 
                n_episodes=10,
                render=False
            )
            results["validation"] = val_results
            
            logger.info(f"Validation Results:")
            logger.info(f"  Average Return: {val_results['avg_total_return']:.2%}")
            logger.info(f"  Average Win Rate: {val_results['avg_win_rate']:.2%}")
            logger.info(f"  Average Trades: {val_results['avg_total_trades']:.1f}")
        
        # Evaluate on test data
        if len(data["test"]) > 0:
            logger.info("Evaluating on test data...")
            test_results, test_episodes = self.agent.evaluate(
                data["test"], 
                n_episodes=10,
                render=False
            )
            results["test"] = test_results
            
            logger.info(f"Test Results:")
            logger.info(f"  Average Return: {test_results['avg_total_return']:.2%}")
            logger.info(f"  Average Win Rate: {test_results['avg_win_rate']:.2%}")
            logger.info(f"  Average Trades: {test_results['avg_total_trades']:.1f}")
        
        # Backtest on combined data
        logger.info("Running backtest on combined data...")
        backtest_results = self.agent.backtest(
            data["combined"], 
            initial_balance=self.config["environment"]["initial_balance"],
            plot=True
        )
        results["backtest"] = backtest_results
        
        return results
    
    def save_results(self, results: dict) -> None:
        """
        Save training and evaluation results
        """
        logger.info("Saving results...")
        
        # Create results directory
        os.makedirs("../results", exist_ok=True)
        
        # Save model
        self.agent.save_model("../models/profitable_trading_model")
        
        # Save evaluation results
        with open("../results/evaluation_results.json", 'w') as f:
            # Convert numpy types to native Python types for JSON serialization
            json_results = {}
            for key, value in results.items():
                if key == "backtest":
                    # Handle backtest results separately
                    json_results[key] = {
                        'statistics': {k: float(v) if isinstance(v, np.number) else v 
                                     for k, v in value['statistics'].items()}
                    }
                else:
                    json_results[key] = {k: float(v) if isinstance(v, np.number) else v 
                                       for k, v in value.items()}
            
            json.dump(json_results, f, indent=2)
        
        # Save configuration
        with open("../results/training_config.json", 'w') as f:
            json.dump(self.config, f, indent=2)
        
        logger.info("Results saved successfully!")
    
    def run_full_pipeline(self) -> dict:
        """
        Run the complete training pipeline
        """
        logger.info("Starting full training pipeline...")
        
        try:
            # Step 1: Collect data
            data = self.collect_data()
            
            # Step 2: Train model
            agent = self.train_model(data)
            
            # Step 3: Evaluate model
            results = self.evaluate_model(data)
            
            # Step 4: Save results
            self.save_results(results)
            
            logger.info("Training pipeline completed successfully!")
            
            # Print summary
            self._print_summary(results)
            
            return results
            
        except Exception as e:
            logger.error(f"Training pipeline failed: {str(e)}")
            raise
    
    def _print_summary(self, results: dict) -> None:
        """
        Print a summary of the training results
        """
        print("\n" + "="*60)
        print("TRAINING SUMMARY")
        print("="*60)
        
        if "validation" in results:
            val_results = results["validation"]
            print(f"VALIDATION PERFORMANCE:")
            print(f"  Average Return: {val_results['avg_total_return']:.2%}")
            print(f"  Average Sharpe Ratio: {val_results['avg_sharpe_ratio']:.3f}")
            print(f"  Average Win Rate: {val_results['avg_win_rate']:.2%}")
            print(f"  Average Max Drawdown: {val_results['avg_max_drawdown']:.2%}")
        
        if "test" in results:
            test_results = results["test"]
            print(f"\nTEST PERFORMANCE:")
            print(f"  Average Return: {test_results['avg_total_return']:.2%}")
            print(f"  Average Sharpe Ratio: {test_results['avg_sharpe_ratio']:.3f}")
            print(f"  Average Win Rate: {test_results['avg_win_rate']:.2%}")
            print(f"  Average Max Drawdown: {test_results['avg_max_drawdown']:.2%}")
        
        if "backtest" in results:
            bt_stats = results["backtest"]["statistics"]
            print(f"\nBACKTEST PERFORMANCE:")
            print(f"  Total Return: {bt_stats['total_return']:.2%}")
            print(f"  Sharpe Ratio: {bt_stats['sharpe_ratio']:.3f}")
            print(f"  Win Rate: {bt_stats['win_rate']:.2%}")
            print(f"  Total Trades: {bt_stats['total_trades']}")
            print(f"  Max Drawdown: {bt_stats['max_drawdown']:.2%}")
        
        print("\nModel saved to: ../models/profitable_trading_model")
        print("Results saved to: ../results/")
        print("="*60)

def main():
    parser = argparse.ArgumentParser(description='Train RL Trading Model')
    parser.add_argument('--config', type=str, help='Path to configuration file')
    parser.add_argument('--symbols', nargs='+', 
                       default=["AAPL", "GOOGL", "MSFT", "TSLA", "NVDA"],
                       help='Trading symbols to train on')
    parser.add_argument('--algorithm', type=str, default='PPO',
                       choices=['PPO', 'A2C', 'DQN', 'SAC'],
                       help='RL algorithm to use')
    parser.add_argument('--timesteps', type=int, default=200000,
                       help='Total training timesteps')
    
    args = parser.parse_args()
    
    # Create trainer
    trainer = TradingModelTrainer(args.config)
    
    # Override config with command line arguments
    if args.symbols:
        trainer.config["data"]["symbols"] = args.symbols
    if args.algorithm:
        trainer.config["model"]["algorithm"] = args.algorithm
    if args.timesteps:
        trainer.config["model"]["total_timesteps"] = args.timesteps
    
    # Run training pipeline
    results = trainer.run_full_pipeline()
    
    return results

if __name__ == "__main__":
    main()
