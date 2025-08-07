# Manual Setup Commands for Windows PowerShell

## Step 1: Navigate to Project Directory
```powershell
cd C:\Users\pruth\TradingAnalysisApp
```

## Step 2: Create Python Virtual Environment
```powershell
# Create virtual environment
python -m venv trading_env

# Activate virtual environment
.\trading_env\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip
```

## Step 3: Install Python Dependencies
```powershell
# Install requirements
pip install -r requirements.txt
```

## Step 4: Create Missing Directories
```powershell
# Create directories one by one
New-Item -ItemType Directory -Path "data" -Force
New-Item -ItemType Directory -Path "models" -Force  
New-Item -ItemType Directory -Path "results" -Force
New-Item -ItemType Directory -Path "logs" -Force
```

## Step 5: Set Up Mobile App
```powershell
# Navigate to mobile app directory
Set-Location mobile_app

# Install npm dependencies
npm install

# Go back to root directory
Set-Location ..
```

## Step 6: Fix Mobile App Directory Structure
```powershell
# Navigate to mobile app src directory
cd mobile_app\src

# Create missing directories
New-Item -ItemType Directory -Path "assets" -Force

# Go back to root
cd ..\..
```

## Step 7: Start the API Server
```powershell
# Make sure virtual environment is activated
.\trading_env\Scripts\Activate.ps1

# Start the FastAPI server
python api_server.py
```

## Step 8: Run Mobile App (in a new PowerShell window)
```powershell
cd C:\Users\pruth\TradingAnalysisApp\mobile_app

# Start Metro bundler
npx react-native start

# In another window, run Android app
npx react-native run-android
```

## Step 9: Train ML Models (optional, in another window)
```powershell
cd C:\Users\pruth\TradingAnalysisApp

# Activate virtual environment
.\trading_env\Scripts\Activate.ps1

# Navigate to ML model directory
cd ml_model

# Start training
python train_model_fixed.py --symbols AAPL GOOGL MSFT
```

## Troubleshooting Commands

### If you get execution policy errors:
```powershell
# Run as Administrator and set execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### If virtual environment activation fails:
```powershell
# Try this alternative activation method
& ".\trading_env\Scripts\Activate.ps1"
```

### If pip install fails:
```powershell
# Try installing packages individually
pip install fastapi uvicorn pandas numpy
pip install opencv-python pillow matplotlib
pip install tensorflow torch
pip install stable-baselines3 gym
pip install yfinance tradingview-ta
```

### Check if everything is working:
```powershell
# Test Python imports
python -c "import fastapi; print('FastAPI OK')"
python -c "import pandas; print('Pandas OK')"
python -c "import cv2; print('OpenCV OK')"

# Test Node.js
node --version
npm --version
```

## Quick Start Commands (Copy-Paste Ready)

### Terminal 1 - API Server:
```powershell
cd C:\Users\pruth\TradingAnalysisApp
.\trading_env\Scripts\Activate.ps1
python api_server.py
```

### Terminal 2 - Mobile App:
```powershell
cd C:\Users\pruth\TradingAnalysisApp\mobile_app
npx react-native start
```

### Terminal 3 - Run Android App:
```powershell
cd C:\Users\pruth\TradingAnalysisApp\mobile_app
npx react-native run-android
```
