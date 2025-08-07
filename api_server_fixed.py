"""
FastAPI Backend Server for Chart Analysis Mobile App
Handles image uploads and integrates with the ML trading analysis model
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn
import os
import sys
import tempfile
import shutil
from datetime import datetime
from typing import Optional, Dict, Any
import logging

# Add the utils directory to Python path to import our analyzer
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

try:
    from utils.chart_analyzer import TradingChartAnalyzer
except ImportError:
    print("Warning: Could not import TradingChartAnalyzer. Make sure the utils module is available.")
    TradingChartAnalyzer = None

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global analyzer instance
analyzer = None

# Initialize the analyzer
def initialize_analyzer():
    """Initialize the trading chart analyzer"""
    global analyzer
    try:
        if TradingChartAnalyzer:
            analyzer = TradingChartAnalyzer()
            logger.info("TradingChartAnalyzer initialized successfully")
        else:
            logger.warning("TradingChartAnalyzer not available, using mock analysis")
    except Exception as e:
        logger.error(f"Failed to initialize analyzer: {str(e)}")
        analyzer = None

# Lifespan event handler (replaces deprecated on_event)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    initialize_analyzer()
    logger.info("Chart Analysis API server started")
    yield
    # Shutdown (if needed)
    logger.info("Chart Analysis API server shutting down")

# Create FastAPI app
app = FastAPI(
    title="Chart Analysis API",
    description="AI-powered trading chart analysis API for mobile app",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for mobile app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Chart Analysis API", "status": "running", "version": "1.0.0"}

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "analyzer_available": analyzer is not None
    }

@app.get("/api/model-info")
async def get_model_info():
    """Get information about the analysis model"""
    return {
        "model_name": "TradingChartAnalyzer",
        "version": "1.0.0",
        "features": [
            "Pattern Recognition",
            "Support/Resistance Detection",
            "Trend Analysis",
            "Trading Signal Generation",
            "Risk Management Advice"
        ],
        "supported_formats": ["jpg", "jpeg", "png", "bmp"],
        "max_file_size": "10MB",
        "analyzer_loaded": analyzer is not None
    }

@app.post("/api/analyze-chart")
async def analyze_chart(
    background_tasks: BackgroundTasks,
    image: UploadFile = File(..., description="Chart image file")
):
    """
    Analyze uploaded chart image
    """
    try:
        # Validate file
        if not image.content_type or not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Check file size (10MB limit)
        if image.size and image.size > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File size must be less than 10MB")
        
        # Create temporary file
        temp_dir = tempfile.mkdtemp()
        temp_file_path = os.path.join(temp_dir, f"chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{image.filename}")
        
        try:
            # Save uploaded file
            with open(temp_file_path, "wb") as buffer:
                shutil.copyfileobj(image.file, buffer)
            
            # Analyze the chart
            if analyzer:
                # Use the actual analyzer
                analysis_result = analyzer.analyze_chart_screenshot(temp_file_path)
            else:
                # Use mock analysis if analyzer is not available
                analysis_result = create_mock_analysis()
            
            # Schedule cleanup of temp file
            background_tasks.add_task(cleanup_temp_file, temp_dir)
            
            # Return results
            return {
                "success": True,
                "result": analysis_result,
                "timestamp": datetime.now().isoformat(),
                "filename": image.filename
            }
            
        except Exception as e:
            # Clean up on error
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            
            logger.error(f"Analysis error: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

def cleanup_temp_file(temp_dir: str):
    """Clean up temporary files"""
    try:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            logger.info(f"Cleaned up temporary directory: {temp_dir}")
    except Exception as e:
        logger.error(f"Failed to clean up temp directory {temp_dir}: {str(e)}")

def create_mock_analysis() -> Dict[str, Any]:
    """
    Create mock analysis result when the actual analyzer is not available
    """
    return {
        "timestamp": datetime.now().isoformat(),
        "image_info": {
            "processed": True,
            "dimensions": [800, 600],
            "mock": True
        },
        "chart_data": {
            "chart_type": "candlestick",
            "price_levels": [150.25, 152.80, 148.90, 155.00],
            "timeframes": ["1h"]
        },
        "pattern_analysis": {
            "support_resistance": {
                "support_levels": [148.90, 150.25],
                "resistance_levels": [152.80, 155.00],
                "confidence": 0.8
            },
            "trend_lines": {
                "overall_trend": "bullish",
                "trend_strength": 0.7,
                "uptrend_lines": 3,
                "downtrend_lines": 1
            },
            "candlestick_patterns": {
                "pattern": "bullish_momentum",
                "confidence": 0.75
            }
        },
        "trading_signals": {
            "overall_sentiment": "bullish",
            "confidence": 0.78,
            "entry_signals": [
                {
                    "type": "support_bounce",
                    "action": "buy",
                    "levels": [148.90, 150.25],
                    "confidence": 0.8
                },
                {
                    "type": "trend_following",
                    "action": "buy",
                    "confidence": 0.7
                }
            ],
            "exit_signals": [
                {
                    "type": "resistance_rejection",
                    "action": "sell",
                    "levels": [152.80, 155.00],
                    "confidence": 0.8
                }
            ]
        },
        "recommendations": {
            "primary_action": "buy",
            "confidence_score": 0.78,
            "reasoning": [
                "Multiple bullish signals detected",
                "Strong uptrend confirmed",
                "Support levels holding well"
            ],
            "key_levels": {
                "support": 148.90,
                "resistance": 155.00
            },
            "risk_management": [
                "Place stop loss below key support level",
                "Consider taking profits near resistance level"
            ]
        }
    }

# Optional: Analysis history endpoints (if you want server-side storage)
@app.get("/api/analysis-history")
async def get_analysis_history():
    """Get analysis history - placeholder for future implementation"""
    return {
        "analyses": [],
        "message": "Server-side history storage not implemented yet"
    }

@app.post("/api/save-analysis")
async def save_analysis(analysis_data: dict):
    """Save analysis - placeholder for future implementation"""
    return {
        "success": False,
        "message": "Server-side storage not implemented yet"
    }

@app.delete("/api/analysis/{analysis_id}")
async def delete_analysis(analysis_id: str):
    """Delete analysis - placeholder for future implementation"""
    return {
        "success": False,
        "message": "Server-side storage not implemented yet"
    }

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "timestamp": datetime.now().isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "timestamp": datetime.now().isoformat()
        }
    )

if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        reload=True  # Remove in production
    )
