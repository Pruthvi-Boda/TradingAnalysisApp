"""
Chart Analyzer for Processing Trading Chart Screenshots
Uses computer vision and ML to analyze chart patterns and provide trading insights
"""

import cv2
import numpy as np
from PIL import Image, ImageEnhance
import pytesseract
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import logging
import json
from datetime import datetime
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
import io
import base64

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradingChartAnalyzer:
    """
    Analyzes trading charts from screenshots and provides trading insights
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path
        self.pattern_model = None
        self.scaler = MinMaxScaler()
        
        # Chart pattern templates
        self.patterns = {
            'support_resistance': self._detect_support_resistance,
            'trend_lines': self._detect_trend_lines,
            'candlestick_patterns': self._detect_candlestick_patterns,
            'volume_analysis': self._analyze_volume,
            'technical_indicators': self._extract_technical_indicators
        }
        
        # Load pre-trained model if available
        if model_path:
            try:
                self.pattern_model = tf.keras.models.load_model(model_path)
                logger.info(f"Loaded pattern recognition model from {model_path}")
            except Exception as e:
                logger.warning(f"Could not load model: {str(e)}")
    
    def analyze_chart_screenshot(self, image_path: str) -> Dict[str, Any]:
        """
        Main function to analyze a trading chart screenshot
        """
        try:
            # Load and preprocess image
            image = self._load_and_preprocess_image(image_path)
            
            # Extract chart data
            chart_data = self._extract_chart_data(image)
            
            # Analyze patterns
            pattern_analysis = self._analyze_patterns(image, chart_data)
            
            # Generate trading signals
            signals = self._generate_trading_signals(pattern_analysis, chart_data)
            
            # Create comprehensive analysis
            analysis = {
                'timestamp': datetime.now().isoformat(),
                'image_info': {
                    'path': image_path,
                    'dimensions': image.shape[:2],
                    'processed': True
                },
                'chart_data': chart_data,
                'pattern_analysis': pattern_analysis,
                'trading_signals': signals,
                'recommendations': self._generate_recommendations(signals, pattern_analysis)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing chart: {str(e)}")
            return {'error': str(e), 'timestamp': datetime.now().isoformat()}
    
    def _load_and_preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Load and preprocess the chart image
        """
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image from {image_path}")
        
        # Convert to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Enhance image quality
        pil_image = Image.fromarray(image)
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(pil_image)
        enhanced_image = enhancer.enhance(1.2)
        
        # Enhance sharpness
        enhancer = ImageEnhance.Sharpness(enhanced_image)
        enhanced_image = enhancer.enhance(1.1)
        
        # Convert back to numpy array
        processed_image = np.array(enhanced_image)
        
        logger.info(f"Processed image with shape: {processed_image.shape}")
        return processed_image
    
    def _extract_chart_data(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Extract numerical data from the chart using OCR and image processing
        """
        # Convert to grayscale for better OCR
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Extract text using OCR
        try:
            ocr_data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            # Filter and process OCR results
            text_info = []
            for i, text in enumerate(ocr_data['text']):
                if text.strip() and ocr_data['conf'][i] > 30:  # Confidence threshold
                    text_info.append({
                        'text': text.strip(),
                        'confidence': ocr_data['conf'][i],
                        'bbox': (ocr_data['left'][i], ocr_data['top'][i], 
                               ocr_data['width'][i], ocr_data['height'][i])
                    })
        except Exception as e:
            logger.warning(f"OCR extraction failed: {str(e)}")
            text_info = []
        
        # Extract price levels and timeframes
        prices = self._extract_price_levels(text_info)
        timeframes = self._extract_timeframes(text_info)
        
        # Detect chart type (candlestick, line, etc.)
        chart_type = self._detect_chart_type(image)
        
        return {
            'ocr_text': text_info,
            'price_levels': prices,
            'timeframes': timeframes,
            'chart_type': chart_type,
            'image_dimensions': image.shape[:2]
        }
    
    def _extract_price_levels(self, text_info: List[Dict]) -> List[float]:
        """
        Extract price levels from OCR text
        """
        prices = []
        for info in text_info:
            text = info['text']
            # Look for price-like patterns (numbers with decimals)
            try:
                # Remove common non-numeric characters
                cleaned_text = text.replace(',', '').replace('$', '')
                if '.' in cleaned_text and cleaned_text.replace('.', '').isdigit():
                    price = float(cleaned_text)
                    if 0.01 < price < 1000000:  # Reasonable price range
                        prices.append(price)
            except ValueError:
                continue
        
        # Remove duplicates and sort
        prices = sorted(list(set(prices)))
        return prices
    
    def _extract_timeframes(self, text_info: List[Dict]) -> List[str]:
        """
        Extract timeframe information from OCR text
        """
        timeframes = []
        time_patterns = ['1m', '5m', '15m', '30m', '1h', '4h', '1d', '1w', '1M']
        
        for info in text_info:
            text = info['text']
            for pattern in time_patterns:
                if pattern in text:
                    timeframes.append(pattern)
        
        return list(set(timeframes))
    
    def _detect_chart_type(self, image: np.ndarray) -> str:
        """
        Detect the type of chart (candlestick, line chart, etc.)
        """
        # Convert to HSV for better color detection
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        # Look for typical candlestick colors (red and green)
        red_mask = cv2.inRange(hsv, np.array([0, 50, 50]), np.array([10, 255, 255]))
        green_mask = cv2.inRange(hsv, np.array([50, 50, 50]), np.array([70, 255, 255]))
        
        red_pixels = cv2.countNonZero(red_mask)
        green_pixels = cv2.countNonZero(green_mask)
        
        # If significant red and green pixels, likely candlestick
        if red_pixels > 1000 and green_pixels > 1000:
            return "candlestick"
        else:
            return "line_chart"
    
    def _analyze_patterns(self, image: np.ndarray, chart_data: Dict) -> Dict[str, Any]:
        """
        Analyze chart patterns using computer vision techniques
        """
        analysis = {}
        
        # Run all pattern detection algorithms
        for pattern_name, pattern_func in self.patterns.items():
            try:
                pattern_result = pattern_func(image, chart_data)
                analysis[pattern_name] = pattern_result
            except Exception as e:
                logger.warning(f"Pattern analysis failed for {pattern_name}: {str(e)}")
                analysis[pattern_name] = {'error': str(e)}
        
        return analysis
    
    def _detect_support_resistance(self, image: np.ndarray, chart_data: Dict) -> Dict[str, Any]:
        """
        Detect support and resistance levels
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Detect horizontal lines using Hough Line Transform
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)
        
        horizontal_lines = []
        if lines is not None:
            for rho, theta in lines[:, 0]:
                # Filter for horizontal lines (theta close to 0 or π)
                if abs(theta) < 0.1 or abs(theta - np.pi) < 0.1:
                    horizontal_lines.append({'rho': rho, 'theta': theta})
        
        # Estimate support/resistance levels based on price data and horizontal lines
        prices = chart_data.get('price_levels', [])
        
        support_levels = []
        resistance_levels = []
        
        if prices:
            # Simple heuristic: bottom 30% as potential support, top 30% as resistance
            sorted_prices = sorted(prices)
            n = len(sorted_prices)
            support_threshold = sorted_prices[int(n * 0.3)]
            resistance_threshold = sorted_prices[int(n * 0.7)]
            
            support_levels = [p for p in prices if p <= support_threshold]
            resistance_levels = [p for p in prices if p >= resistance_threshold]
        
        return {
            'support_levels': support_levels,
            'resistance_levels': resistance_levels,
            'horizontal_lines_detected': len(horizontal_lines),
            'confidence': 0.7 if horizontal_lines else 0.3
        }
    
    def _detect_trend_lines(self, image: np.ndarray, chart_data: Dict) -> Dict[str, Any]:
        """
        Detect trend lines in the chart
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Detect lines using Hough Line Transform
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=80)
        
        uptrend_lines = []
        downtrend_lines = []
        
        if lines is not None:
            for rho, theta in lines[:, 0]:
                angle = np.degrees(theta)
                
                # Classify trend lines based on angle
                if 15 <= angle <= 75:  # Uptrend
                    uptrend_lines.append({'rho': rho, 'theta': theta, 'angle': angle})
                elif 105 <= angle <= 165:  # Downtrend
                    downtrend_lines.append({'rho': rho, 'theta': theta, 'angle': angle})
        
        # Determine overall trend
        if len(uptrend_lines) > len(downtrend_lines):
            overall_trend = "bullish"
        elif len(downtrend_lines) > len(uptrend_lines):
            overall_trend = "bearish"
        else:
            overall_trend = "sideways"
        
        return {
            'uptrend_lines': len(uptrend_lines),
            'downtrend_lines': len(downtrend_lines),
            'overall_trend': overall_trend,
            'trend_strength': abs(len(uptrend_lines) - len(downtrend_lines)) / max(len(uptrend_lines) + len(downtrend_lines), 1)
        }
    
    def _detect_candlestick_patterns(self, image: np.ndarray, chart_data: Dict) -> Dict[str, Any]:
        """
        Detect candlestick patterns
        """
        if chart_data.get('chart_type') != 'candlestick':
            return {'pattern': 'none', 'confidence': 0, 'reason': 'not_candlestick_chart'}
        
        # This is a simplified pattern detection
        # In a real implementation, you'd use more sophisticated image processing
        
        # Convert to HSV for color analysis
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        # Count red vs green candles
        red_mask = cv2.inRange(hsv, np.array([0, 50, 50]), np.array([10, 255, 255]))
        green_mask = cv2.inRange(hsv, np.array([50, 50, 50]), np.array([70, 255, 255]))
        
        red_pixels = cv2.countNonZero(red_mask)
        green_pixels = cv2.countNonZero(green_mask)
        
        # Simple pattern recognition based on color distribution
        if green_pixels > red_pixels * 2:
            pattern = "bullish_momentum"
            confidence = 0.6
        elif red_pixels > green_pixels * 2:
            pattern = "bearish_momentum"
            confidence = 0.6
        else:
            pattern = "consolidation"
            confidence = 0.4
        
        return {
            'pattern': pattern,
            'confidence': confidence,
            'red_candles_ratio': red_pixels / (red_pixels + green_pixels + 1),
            'green_candles_ratio': green_pixels / (red_pixels + green_pixels + 1)
        }
    
    def _analyze_volume(self, image: np.ndarray, chart_data: Dict) -> Dict[str, Any]:
        """
        Analyze volume information if available
        """
        # Look for volume bars at the bottom of the chart
        height, width = image.shape[:2]
        
        # Focus on bottom 30% of image where volume bars usually are
        volume_region = image[int(height * 0.7):, :]
        
        # Convert to grayscale
        gray_volume = cv2.cvtColor(volume_region, cv2.COLOR_RGB2GRAY)
        
        # Detect vertical bars (volume bars)
        edges = cv2.Canny(gray_volume, 50, 150)
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=30)
        
        vertical_lines = 0
        if lines is not None:
            for rho, theta in lines[:, 0]:
                angle = np.degrees(theta)
                if 80 <= angle <= 100:  # Vertical lines
                    vertical_lines += 1
        
        volume_detected = vertical_lines > 5
        
        return {
            'volume_detected': volume_detected,
            'volume_bars_count': vertical_lines,
            'volume_region_analyzed': True
        }
    
    def _extract_technical_indicators(self, image: np.ndarray, chart_data: Dict) -> Dict[str, Any]:
        """
        Try to identify technical indicators on the chart
        """
        # Look for common indicator names in OCR text
        indicator_keywords = [
            'RSI', 'MACD', 'SMA', 'EMA', 'Bollinger', 'Stochastic',
            'Moving Average', 'Volume', 'ATR', 'ADX'
        ]
        
        detected_indicators = []
        ocr_texts = [info['text'].upper() for info in chart_data.get('ocr_text', [])]
        
        for keyword in indicator_keywords:
            if any(keyword.upper() in text for text in ocr_texts):
                detected_indicators.append(keyword)
        
        return {
            'indicators_detected': detected_indicators,
            'indicator_count': len(detected_indicators),
            'has_overlays': len(detected_indicators) > 0
        }
    
    def _generate_trading_signals(self, pattern_analysis: Dict, chart_data: Dict) -> Dict[str, Any]:
        """
        Generate trading signals based on pattern analysis
        """
        signals = {
            'entry_signals': [],
            'exit_signals': [],
            'overall_sentiment': 'neutral',
            'confidence': 0.5,
            'risk_areas': [],
            'profit_targets': []
        }
        
        # Support/Resistance signals
        sr_data = pattern_analysis.get('support_resistance', {})
        if sr_data.get('support_levels'):
            signals['entry_signals'].append({
                'type': 'support_bounce',
                'levels': sr_data['support_levels'],
                'action': 'buy',
                'confidence': sr_data.get('confidence', 0.5)
            })
        
        if sr_data.get('resistance_levels'):
            signals['exit_signals'].append({
                'type': 'resistance_rejection',
                'levels': sr_data['resistance_levels'],
                'action': 'sell',
                'confidence': sr_data.get('confidence', 0.5)
            })
        
        # Trend signals
        trend_data = pattern_analysis.get('trend_lines', {})
        overall_trend = trend_data.get('overall_trend', 'sideways')
        
        if overall_trend == 'bullish':
            signals['overall_sentiment'] = 'bullish'
            signals['entry_signals'].append({
                'type': 'trend_following',
                'action': 'buy',
                'confidence': trend_data.get('trend_strength', 0.5)
            })
        elif overall_trend == 'bearish':
            signals['overall_sentiment'] = 'bearish'
            signals['entry_signals'].append({
                'type': 'trend_following',
                'action': 'sell',
                'confidence': trend_data.get('trend_strength', 0.5)
            })
        
        # Candlestick pattern signals
        candle_data = pattern_analysis.get('candlestick_patterns', {})
        candle_pattern = candle_data.get('pattern', 'none')
        
        if candle_pattern == 'bullish_momentum':
            signals['entry_signals'].append({
                'type': 'momentum',
                'action': 'buy',
                'confidence': candle_data.get('confidence', 0.5)
            })
        elif candle_pattern == 'bearish_momentum':
            signals['entry_signals'].append({
                'type': 'momentum',
                'action': 'sell',
                'confidence': candle_data.get('confidence', 0.5)
            })
        
        # Calculate overall confidence
        all_confidences = []
        for signal in signals['entry_signals'] + signals['exit_signals']:
            all_confidences.append(signal.get('confidence', 0.5))
        
        if all_confidences:
            signals['confidence'] = np.mean(all_confidences)
        
        return signals
    
    def _generate_recommendations(self, signals: Dict, pattern_analysis: Dict) -> Dict[str, Any]:
        """
        Generate actionable trading recommendations
        """
        recommendations = {
            'primary_action': 'hold',
            'reasoning': [],
            'risk_management': [],
            'key_levels': {},
            'timeframe_suggestions': [],
            'confidence_score': signals.get('confidence', 0.5)
        }
        
        # Analyze signals to generate primary action
        buy_signals = len([s for s in signals['entry_signals'] if s.get('action') == 'buy'])
        sell_signals = len([s for s in signals['entry_signals'] if s.get('action') == 'sell'])
        
        if buy_signals > sell_signals:
            recommendations['primary_action'] = 'buy'
            recommendations['reasoning'].append("Multiple bullish signals detected")
        elif sell_signals > buy_signals:
            recommendations['primary_action'] = 'sell'
            recommendations['reasoning'].append("Multiple bearish signals detected")
        else:
            recommendations['primary_action'] = 'hold'
            recommendations['reasoning'].append("Mixed or weak signals detected")
        
        # Add risk management advice
        sr_data = pattern_analysis.get('support_resistance', {})
        if sr_data.get('support_levels'):
            recommendations['key_levels']['support'] = min(sr_data['support_levels'])
            recommendations['risk_management'].append("Place stop loss below key support level")
        
        if sr_data.get('resistance_levels'):
            recommendations['key_levels']['resistance'] = max(sr_data['resistance_levels'])
            recommendations['risk_management'].append("Consider taking profits near resistance level")
        
        # Timeframe suggestions based on detected patterns
        trend_strength = pattern_analysis.get('trend_lines', {}).get('trend_strength', 0)
        if trend_strength > 0.7:
            recommendations['timeframe_suggestions'].append("Strong trend - suitable for swing trading")
        else:
            recommendations['timeframe_suggestions'].append("Weak trend - consider shorter timeframes")
        
        return recommendations
    
    def generate_report(self, analysis: Dict) -> str:
        """
        Generate a human-readable analysis report
        """
        if 'error' in analysis:
            return f"Analysis Error: {analysis['error']}"
        
        report = []
        report.append("=" * 50)
        report.append("TRADING CHART ANALYSIS REPORT")
        report.append("=" * 50)
        report.append(f"Analysis Time: {analysis.get('timestamp', 'Unknown')}")
        report.append("")
        
        # Chart Information
        report.append("CHART INFORMATION:")
        chart_data = analysis.get('chart_data', {})
        report.append(f"  Chart Type: {chart_data.get('chart_type', 'Unknown')}")
        report.append(f"  Price Levels Detected: {len(chart_data.get('price_levels', []))}")
        report.append(f"  Timeframes: {', '.join(chart_data.get('timeframes', ['None']))}")
        report.append("")
        
        # Trading Signals
        signals = analysis.get('trading_signals', {})
        report.append("TRADING SIGNALS:")
        report.append(f"  Overall Sentiment: {signals.get('overall_sentiment', 'neutral').upper()}")
        report.append(f"  Signal Confidence: {signals.get('confidence', 0.5):.1%}")
        report.append(f"  Entry Signals: {len(signals.get('entry_signals', []))}")
        report.append(f"  Exit Signals: {len(signals.get('exit_signals', []))}")
        report.append("")
        
        # Recommendations
        recs = analysis.get('recommendations', {})
        report.append("RECOMMENDATIONS:")
        report.append(f"  Primary Action: {recs.get('primary_action', 'hold').upper()}")
        report.append(f"  Confidence Score: {recs.get('confidence_score', 0.5):.1%}")
        
        if recs.get('reasoning'):
            report.append("  Reasoning:")
            for reason in recs['reasoning']:
                report.append(f"    - {reason}")
        
        if recs.get('key_levels'):
            report.append("  Key Levels:")
            for level_type, level_value in recs['key_levels'].items():
                report.append(f"    {level_type.capitalize()}: {level_value}")
        
        if recs.get('risk_management'):
            report.append("  Risk Management:")
            for risk_advice in recs['risk_management']:
                report.append(f"    - {risk_advice}")
        
        report.append("")
        report.append("=" * 50)
        
        return "\n".join(report)

# Example usage and testing
if __name__ == "__main__":
    analyzer = TradingChartAnalyzer()
    
    # This would be used with an actual chart image
    # analysis = analyzer.analyze_chart_screenshot("path/to/chart.png")
    # report = analyzer.generate_report(analysis)
    # print(report)
    
    print("Trading Chart Analyzer initialized successfully!")
    print("Ready to analyze chart screenshots.")
