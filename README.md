# Trading Analysis App

A comprehensive AI-powered trading analysis application that combines reinforcement learning models with mobile app functionality to analyze trading charts and provide profitable trading insights.

## 🚀 Features

### Machine Learning Engine
- **Reinforcement Learning Trading Models**: Uses PPO, A2C, DQN, and SAC algorithms
- **Real-time Data Integration**: Fetches data from TradingView and other financial APIs
- **Advanced Technical Analysis**: RSI, MACD, Bollinger Bands, support/resistance detection
- **Backtesting & Optimization**: Comprehensive strategy testing and performance evaluation

### Mobile App (iOS & Android)
- **Chart Screenshot Analysis**: Upload trading chart images for AI analysis
- **Real-time Trading Signals**: Get entry/exit points and risk management advice
- **Pattern Recognition**: Automatic detection of candlestick patterns and trends
- **History Management**: Save and review past analyses
- **Beautiful UI**: Modern, intuitive interface with real-time progress tracking

### Chart Analysis Features
- Support and resistance level detection
- Trend line analysis
- Candlestick pattern recognition
- Volume analysis
- Technical indicator extraction
- Risk management recommendations

## 📁 Project Structure

```
TradingAnalysisApp/
├── ml_model/                     # Machine Learning Components
│   ├── trading_environment.py    # RL Environment
│   ├── rl_agent.py               # RL Agent Implementation
│   └── train_model_fixed.py      # Training Pipeline
├── mobile_app/                   # React Native Mobile App
│   ├── src/
│   │   ├── screens/              # App Screens
│   │   │   ├── HomeScreen.js
│   │   │   ├── CameraScreen.js
│   │   │   ├── AnalysisScreen.js
│   │   │   ├── ResultScreen.js
│   │   │   └── HistoryScreen.js
│   │   └── services/
│   │       └── api.js            # API Service
│   ├── App.js                    # Main App Component
│   └── package.json              # Dependencies
├── utils/                        # Utility Modules
│   ├── tradingview_data.py       # Data Fetching
│   └── chart_analyzer.py         # Image Analysis
├── data/                         # Training Data Storage
├── models/                       # Saved ML Models
├── api_server.py                 # FastAPI Backend Server
├── requirements.txt              # Python Dependencies
└── README.md                     # This file
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- React Native CLI
- Android Studio (for Android development)
- Xcode (for iOS development, macOS only)

### 1. Clone the Repository
```bash
git clone <repository-url>
cd TradingAnalysisApp
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python -m venv trading_env

# Activate virtual environment
# On Windows:
trading_env\Scripts\activate
# On macOS/Linux:
source trading_env/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Set Up Mobile App

```bash
cd mobile_app

# Install dependencies
npm install

# For iOS (macOS only)
cd ios && pod install && cd ..

# For Android - ensure Android SDK is installed
```

### 4. Install Additional Dependencies

For advanced chart analysis features, install:
```bash
# Install Tesseract for OCR (Windows)
# Download from: https://github.com/tesseract-ocr/tesseract

# Install TA-Lib (Technical Analysis Library)
# Windows: Download from https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib
pip install TA_Lib-0.4.26-cp39-cp39-win_amd64.whl  # adjust for your Python version

# For macOS/Linux:
pip install TA-Lib
```

## 🚀 Running the Application

### 1. Start the ML Training (Optional)
```bash
# Train the reinforcement learning model
cd ml_model
python train_model_fixed.py --symbols AAPL GOOGL MSFT --algorithm PPO --timesteps 200000
```

### 2. Start the API Server
```bash
# Start the FastAPI backend server
python api_server.py
```
The API will be available at `http://localhost:8000`

### 3. Run the Mobile App

```bash
cd mobile_app

# Start Metro bundler
npx react-native start

# Run on Android
npx react-native run-android

# Run on iOS (macOS only)
npx react-native run-ios
```

## 📊 Usage

### Training ML Models

1. **Data Collection**: The system automatically fetches historical data from TradingView
2. **Model Training**: Run the training pipeline with your preferred symbols and algorithms
3. **Backtesting**: Evaluate model performance on historical data
4. **Optimization**: Fine-tune hyperparameters for better results

### Mobile App Workflow

1. **Launch App**: Open the Chart Analysis Pro mobile app
2. **Upload Chart**: Take a photo or upload a screenshot of your trading chart
3. **AI Analysis**: The app processes the image and analyzes patterns
4. **Get Insights**: View trading signals, support/resistance levels, and recommendations
5. **Risk Management**: Follow the provided risk management advice
6. **Save Results**: Store analyses in your history for future reference

## 🔧 Configuration

### API Configuration
Edit `mobile_app/src/services/api.js` to change the backend URL:
```javascript
const API_BASE_URL = 'http://your-server:8000';
```

### ML Model Parameters
Modify training parameters in `ml_model/train_model_fixed.py`:
```python
config = {
    "model": {
        "algorithm": "PPO",  # PPO, A2C, DQN, SAC
        "total_timesteps": 200000,
        "n_envs": 4
    },
    "environment": {
        "initial_balance": 10000,
        "transaction_fee": 0.001,
        "max_position_size": 0.2
    }
}
```

## 🎯 Key Components

### Reinforcement Learning Agent
- **Environment**: Custom OpenAI Gym environment for trading
- **Algorithms**: Multiple RL algorithms (PPO, A2C, DQN, SAC)
- **Rewards**: Profit-based reward system with risk management
- **Features**: Technical indicators, market sentiment, portfolio state

### Chart Analyzer
- **Computer Vision**: OpenCV-based image processing
- **Pattern Detection**: Automated recognition of trading patterns
- **OCR Integration**: Extract text and price levels from charts
- **Signal Generation**: Convert visual patterns to trading signals

### Mobile App Features
- **Cross-platform**: Runs on both iOS and Android
- **Real-time Analysis**: Progressive loading with status updates
- **Offline Storage**: Local storage for analysis history
- **Share Functionality**: Export and share analysis results

## 🔮 Advanced Features

### Model Optimization
- **Hyperparameter Tuning**: Grid search and Bayesian optimization
- **Multi-timeframe Analysis**: Combine signals from different timeframes
- **Ensemble Methods**: Combine multiple models for better accuracy
- **Risk-adjusted Returns**: Optimize for Sharpe ratio and max drawdown

### API Extensions
- **WebSocket Support**: Real-time data streaming
- **Authentication**: User accounts and API key management
- **Rate Limiting**: Prevent API abuse
- **Caching**: Redis-based result caching

### Mobile Enhancements
- **Push Notifications**: Alert users of important signals
- **Dark Mode**: Theme customization
- **Export Options**: PDF and image export of results
- **Social Features**: Share insights with trading community

## 🚨 Important Notes

### Risk Disclaimer
- **This application is for educational purposes only**
- **Trading involves significant financial risk**
- **Past performance does not guarantee future results**
- **Always do your own research before making trading decisions**

### Model Limitations
- Models are trained on historical data and may not predict future market movements
- Market conditions can change rapidly, affecting model performance
- Always use proper risk management and position sizing
- Consider multiple factors beyond AI recommendations

### Technical Considerations
- **Internet Connection**: Required for data fetching and API calls
- **Device Performance**: ML inference may be slow on older devices
- **Storage**: Analysis history requires local storage space
- **Permissions**: Camera and storage permissions needed for full functionality

## 📱 Deployment

### Backend Deployment
```bash
# Using Docker
docker build -t trading-analysis-api .
docker run -p 8000:8000 trading-analysis-api

# Using cloud services (AWS, GCP, Azure)
# Configure environment variables and deploy using your preferred method
```

### Mobile App Deployment
```bash
# Android - Generate signed APK
cd android
./gradlew assembleRelease

# iOS - Build for App Store
# Open ios/TradingAnalysisApp.xcworkspace in Xcode and follow App Store guidelines
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support, issues, or feature requests:
- Create an issue on GitHub
- Join our Discord community
- Email: support@tradinganalysis.com

## 🙏 Acknowledgments

- **TradingView** for market data APIs
- **OpenAI** for Gym environment framework
- **Stable Baselines3** for RL implementations
- **React Native** for cross-platform mobile development
- **FastAPI** for the backend framework
- **OpenCV** for computer vision capabilities

---

**Happy Trading! 📈**

Remember: Trade responsibly and never risk more than you can afford to lose.
