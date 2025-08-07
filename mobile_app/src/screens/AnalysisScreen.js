import React, {useState, useEffect} from 'react';
import {
  View,
  Text,
  StyleSheet,
  Image,
  Dimensions,
  BackHandler,
  Alert,
} from 'react-native';
import {Progress} from 'react-native-elements';
import Icon from 'react-native-vector-icons/MaterialIcons';
import LinearGradient from 'react-native-linear-gradient';
import AnimatedLoader from 'react-native-animated-loader';
import {showMessage} from 'react-native-flash-message';

// Import API service
import {analyzeChartImage} from '../services/api';

const {width} = Dimensions.get('window');

const AnalysisScreen = ({route, navigation}) => {
  const [progress, setProgress] = useState(0);
  const [currentStep, setCurrentStep] = useState(0);
  const [isAnalyzing, setIsAnalyzing] = useState(true);
  const {imageData} = route.params;

  const analysisSteps = [
    'Uploading image...',
    'Processing chart data...',
    'Detecting patterns...',
    'Analyzing trends...',
    'Generating signals...',
    'Preparing results...',
  ];

  useEffect(() => {
    // Prevent back navigation during analysis
    const backHandler = BackHandler.addEventListener('hardwareBackPress', () => {
      if (isAnalyzing) {
        Alert.alert(
          'Analysis in Progress',
          'Please wait for the analysis to complete.',
          [{text: 'OK'}]
        );
        return true; // Prevent default back action
      }
      return false;
    });

    // Start analysis process
    startAnalysis();

    return () => backHandler.remove();
  }, []);

  const startAnalysis = async () => {
    try {
      // Simulate progress steps
      const stepDuration = 2000; // 2 seconds per step
      const totalSteps = analysisSteps.length;

      for (let i = 0; i < totalSteps; i++) {
        setCurrentStep(i);
        
        // Animate progress for current step
        const stepProgress = (i + 1) / totalSteps;
        animateProgress(stepProgress);
        
        // Wait for step duration
        await new Promise(resolve => setTimeout(resolve, stepDuration));
      }

      // Make actual API call (or mock analysis)
      const analysisResult = await performActualAnalysis(imageData);
      
      // Analysis complete
      setIsAnalyzing(false);
      
      // Navigate to results
      setTimeout(() => {
        navigation.replace('Result', {
          analysisResult: analysisResult,
          imageData: imageData,
        });
      }, 500);

    } catch (error) {
      console.error('Analysis error:', error);
      setIsAnalyzing(false);
      
      showMessage({
        message: 'Analysis Failed',
        description: error.message || 'Something went wrong during analysis',
        type: 'danger',
        duration: 4000,
      });

      // Navigate back to camera screen
      setTimeout(() => {
        navigation.goBack();
      }, 2000);
    }
  };

  const animateProgress = (targetProgress) => {
    const currentProgress = progress;
    const progressDiff = targetProgress - currentProgress;
    const steps = 20;
    const stepSize = progressDiff / steps;
    const stepDuration = 100;

    let step = 0;
    const interval = setInterval(() => {
      step++;
      const newProgress = currentProgress + (stepSize * step);
      
      if (step >= steps) {
        setProgress(targetProgress);
        clearInterval(interval);
      } else {
        setProgress(newProgress);
      }
    }, stepDuration);
  };

  const performActualAnalysis = async (imageData) => {
    // This would typically call your backend API
    // For now, we'll simulate the analysis with mock data
    
    try {
      // Uncomment this when you have a backend API ready
      // const result = await analyzeChartImage(imageData);
      // return result;

      // Mock analysis result
      const mockResult = {
        timestamp: new Date().toISOString(),
        image_info: {
          path: imageData.uri,
          dimensions: [800, 600],
          processed: true,
        },
        chart_data: {
          chart_type: 'candlestick',
          price_levels: [150.25, 152.80, 148.90, 155.00],
          timeframes: ['1h'],
        },
        pattern_analysis: {
          support_resistance: {
            support_levels: [148.90, 150.25],
            resistance_levels: [152.80, 155.00],
            confidence: 0.8,
          },
          trend_lines: {
            overall_trend: 'bullish',
            trend_strength: 0.7,
            uptrend_lines: 3,
            downtrend_lines: 1,
          },
          candlestick_patterns: {
            pattern: 'bullish_momentum',
            confidence: 0.75,
          },
        },
        trading_signals: {
          overall_sentiment: 'bullish',
          confidence: 0.78,
          entry_signals: [
            {
              type: 'support_bounce',
              action: 'buy',
              levels: [148.90, 150.25],
              confidence: 0.8,
            },
            {
              type: 'trend_following',
              action: 'buy',
              confidence: 0.7,
            },
          ],
          exit_signals: [
            {
              type: 'resistance_rejection',
              action: 'sell',
              levels: [152.80, 155.00],
              confidence: 0.8,
            },
          ],
        },
        recommendations: {
          primary_action: 'buy',
          confidence_score: 0.78,
          reasoning: [
            'Multiple bullish signals detected',
            'Strong uptrend confirmed',
            'Support levels holding well',
          ],
          key_levels: {
            support: 148.90,
            resistance: 155.00,
          },
          risk_management: [
            'Place stop loss below key support level',
            'Consider taking profits near resistance level',
          ],
        },
      };

      return mockResult;
    } catch (error) {
      throw new Error('Failed to analyze chart: ' + error.message);
    }
  };

  return (
    <LinearGradient colors={['#1e3a8a', '#3b82f6']} style={styles.container}>
      <View style={styles.content}>
        {/* Image Preview */}
        <View style={styles.imageSection}>
          <Image source={{uri: imageData.uri}} style={styles.chartImage} />
          <View style={styles.imageOverlay}>
            <AnimatedLoader
              visible={true}
              overlayColor="rgba(255,255,255,0.8)"
              source={require('../assets/analysis-loader.json')}
              animationStyle={styles.lottieAnimation}
              speed={1}
            />
          </View>
        </View>

        {/* Progress Section */}
        <View style={styles.progressSection}>
          <Text style={styles.title}>Analyzing Your Chart</Text>
          
          <View style={styles.progressContainer}>
            <Progress
              percent={progress * 100}
              filledColor="#10b981"
              unfilledColor="rgba(255,255,255,0.3)"
              borderColor="transparent"
              height={8}
              borderRadius={4}
            />
            <Text style={styles.progressText}>
              {Math.round(progress * 100)}% Complete
            </Text>
          </View>

          {/* Current Step */}
          <View style={styles.stepContainer}>
            <Icon name="analytics" size={24} color="#10b981" />
            <Text style={styles.stepText}>
              {analysisSteps[currentStep]}
            </Text>
          </View>

          {/* Features Being Analyzed */}
          <View style={styles.featuresContainer}>
            <Text style={styles.featuresTitle}>AI Analysis Features</Text>
            
            <View style={styles.featuresList}>
              {[
                'Pattern Recognition',
                'Trend Analysis', 
                'Support & Resistance',
                'Trading Signals',
              ].map((feature, index) => (
                <View key={index} style={styles.featureItem}>
                  <Icon 
                    name={currentStep > index ? "check-circle" : "radio-button-unchecked"} 
                    size={16} 
                    color={currentStep > index ? "#10b981" : "rgba(255,255,255,0.5)"} 
                  />
                  <Text style={[
                    styles.featureText,
                    currentStep > index && styles.featureTextCompleted
                  ]}>
                    {feature}
                  </Text>
                </View>
              ))}
            </View>
          </View>
        </View>

        {/* Tips */}
        <View style={styles.tipContainer}>
          <Icon name="lightbulb-outline" size={16} color="#fbbf24" />
          <Text style={styles.tipText}>
            Our AI is analyzing multiple technical indicators to provide you with the best trading insights.
          </Text>
        </View>
      </View>
    </LinearGradient>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  content: {
    flex: 1,
    padding: 20,
  },
  imageSection: {
    height: 200,
    marginBottom: 30,
    borderRadius: 15,
    overflow: 'hidden',
    position: 'relative',
  },
  chartImage: {
    width: '100%',
    height: '100%',
    resizeMode: 'cover',
  },
  imageOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(0,0,0,0.3)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  lottieAnimation: {
    width: 100,
    height: 100,
  },
  progressSection: {
    backgroundColor: 'rgba(255,255,255,0.1)',
    borderRadius: 15,
    padding: 20,
    marginBottom: 20,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    textAlign: 'center',
    marginBottom: 20,
  },
  progressContainer: {
    marginBottom: 20,
  },
  progressText: {
    color: '#fff',
    fontSize: 14,
    textAlign: 'center',
    marginTop: 10,
    opacity: 0.8,
  },
  stepContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 20,
    paddingHorizontal: 10,
  },
  stepText: {
    color: '#fff',
    fontSize: 16,
    marginLeft: 10,
    fontWeight: '500',
  },
  featuresContainer: {
    marginTop: 10,
  },
  featuresTitle: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 15,
  },
  featuresList: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  featureItem: {
    width: '48%',
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 10,
  },
  featureText: {
    color: 'rgba(255,255,255,0.7)',
    fontSize: 14,
    marginLeft: 8,
  },
  featureTextCompleted: {
    color: '#10b981',
    fontWeight: '500',
  },
  tipContainer: {
    flexDirection: 'row',
    backgroundColor: 'rgba(251, 191, 36, 0.1)',
    padding: 15,
    borderRadius: 10,
    alignItems: 'flex-start',
  },
  tipText: {
    color: '#fbbf24',
    fontSize: 12,
    flex: 1,
    marginLeft: 10,
    lineHeight: 18,
  },
});

export default AnalysisScreen;
