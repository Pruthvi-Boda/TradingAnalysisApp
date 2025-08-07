# Trading Analysis App - Windows Setup Script
# Run this script in PowerShell as Administrator

Write-Host "=== Trading Analysis App Setup for Windows ===" -ForegroundColor Green

# Check if Python is installed
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Python not found! Please install Python 3.8+ from python.org" -ForegroundColor Red
    exit 1
}

# Check if Node.js is installed
Write-Host "Checking Node.js installation..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    Write-Host "Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "Node.js not found! Please install Node.js 16+ from nodejs.org" -ForegroundColor Red
    exit 1
}

# Create Python virtual environment
Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
if (Test-Path "trading_env") {
    Write-Host "Virtual environment already exists, removing old one..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "trading_env"
}

python -m venv trading_env
if ($LASTEXITCODE -eq 0) {
    Write-Host "Virtual environment created successfully" -ForegroundColor Green
} else {
    Write-Host "Failed to create virtual environment" -ForegroundColor Red
    exit 1
}

# Activate virtual environment and install Python dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
& ".\trading_env\Scripts\Activate.ps1"

# Upgrade pip first
python -m pip install --upgrade pip

# Install requirements
pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "Python dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "Failed to install Python dependencies" -ForegroundColor Red
}

# Set up mobile app
Write-Host "Setting up mobile app..." -ForegroundColor Yellow
Set-Location mobile_app

# Install npm dependencies
npm install

if ($LASTEXITCODE -eq 0) {
    Write-Host "Mobile app dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "Failed to install mobile app dependencies" -ForegroundColor Red
}

# Go back to root directory
Set-Location ..

# Create necessary directories if they don't exist
Write-Host "Creating necessary directories..." -ForegroundColor Yellow
$directories = @("data", "models", "results", "logs")
foreach ($dir in $directories) {
    if (!(Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir
        Write-Host "Created directory: $dir" -ForegroundColor Green
    } else {
        Write-Host "Directory already exists: $dir" -ForegroundColor Yellow
    }
}

Write-Host "=== Setup Complete ===" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. To start the API server: python api_server.py" -ForegroundColor White
Write-Host "2. To train models: cd ml_model && python train_model_fixed.py" -ForegroundColor White
Write-Host "3. To run mobile app: cd mobile_app && npx react-native start" -ForegroundColor White
Write-Host ""
Write-Host "Note: Make sure to activate the virtual environment before running Python scripts:" -ForegroundColor Yellow
Write-Host ".\trading_env\Scripts\Activate.ps1" -ForegroundColor White
