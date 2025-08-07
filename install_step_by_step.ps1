# Step-by-Step Installation Script for Trading Analysis App
# This script installs packages in phases to handle dependencies better

Write-Host "=== Trading Analysis App - Step by Step Installation ===" -ForegroundColor Green

# Function to install packages with error handling
function Install-Package {
    param($PackageName)
    Write-Host "Installing $PackageName..." -ForegroundColor Yellow
    try {
        pip install $PackageName
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ $PackageName installed successfully" -ForegroundColor Green
        } else {
            Write-Host "✗ Failed to install $PackageName" -ForegroundColor Red
        }
    } catch {
        Write-Host "✗ Error installing $PackageName : $_" -ForegroundColor Red
    }
}

# Check if virtual environment is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    & ".\trading_env\Scripts\Activate.ps1"
}

Write-Host "`n=== Phase 1: Essential Packages ===" -ForegroundColor Cyan
$essential_packages = @("numpy", "pandas", "requests", "python-dotenv")
foreach ($package in $essential_packages) {
    Install-Package $package
}

Write-Host "`n=== Phase 2: API Framework ===" -ForegroundColor Cyan
$api_packages = @("fastapi", "uvicorn", "python-multipart")
foreach ($package in $api_packages) {
    Install-Package $package
}

Write-Host "`n=== Phase 3: Data Processing ===" -ForegroundColor Cyan
$data_packages = @("yfinance", "matplotlib", "plotly", "sqlalchemy", "schedule")
foreach ($package in $data_packages) {
    Install-Package $package
}

Write-Host "`n=== Phase 4: Image Processing ===" -ForegroundColor Cyan
$image_packages = @("opencv-python", "pillow")
foreach ($package in $image_packages) {
    Install-Package $package
}

Write-Host "`n=== Phase 5: Machine Learning (Optional) ===" -ForegroundColor Cyan
$response = Read-Host "Do you want to install ML packages (TensorFlow, PyTorch)? This may take a while. (y/N)"
if ($response -eq "y" -or $response -eq "Y") {
    Write-Host "Installing TensorFlow..." -ForegroundColor Yellow
    Install-Package "tensorflow"
    
    Write-Host "Installing PyTorch..." -ForegroundColor Yellow  
    Install-Package "torch"
    Install-Package "torchvision"
    
    Write-Host "Installing scikit-learn..." -ForegroundColor Yellow
    Install-Package "scikit-learn"
    
    Write-Host "Installing RL packages..." -ForegroundColor Yellow
    Install-Package "stable-baselines3"
    Install-Package "gymnasium"
    
    Write-Host "Installing additional packages..." -ForegroundColor Yellow
    Install-Package "tradingview-ta"
    Install-Package "seaborn"
    Install-Package "websocket-client"
} else {
    Write-Host "Skipping ML packages. You can install them later with:" -ForegroundColor Yellow
    Write-Host "pip install -r requirements_ml.txt" -ForegroundColor White
}

Write-Host "`n=== Installation Complete ===" -ForegroundColor Green

# Test imports
Write-Host "`n=== Testing Imports ===" -ForegroundColor Cyan
$test_imports = @(
    "import numpy; print('✓ NumPy')",
    "import pandas; print('✓ Pandas')", 
    "import fastapi; print('✓ FastAPI')",
    "import cv2; print('✓ OpenCV')"
)

foreach ($test in $test_imports) {
    try {
        python -c $test
    } catch {
        Write-Host "✗ Import test failed: $test" -ForegroundColor Red
    }
}

Write-Host "`n=== Next Steps ===" -ForegroundColor Yellow
Write-Host "1. Start the API server: python api_server.py" -ForegroundColor White
Write-Host "2. Set up mobile app: cd mobile_app && npm install" -ForegroundColor White
Write-Host "3. Run mobile app: npx react-native start" -ForegroundColor White

Write-Host "`nInstallation completed! Check for any error messages above." -ForegroundColor Green
