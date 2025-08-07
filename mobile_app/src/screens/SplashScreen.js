import React, {useEffect} from 'react';
import {
  View,
  Text,
  StyleSheet,
  StatusBar,
  Dimensions,
} from 'react-native';
import LinearGradient from 'react-native-linear-gradient';
import Icon from 'react-native-vector-icons/MaterialIcons';
import AnimatedLoader from 'react-native-animated-loader';

const {width, height} = Dimensions.get('window');

const SplashScreen = ({navigation}) => {
  useEffect(() => {
    // Initialize app and navigate to home after delay
    const timer = setTimeout(() => {
      navigation.replace('Home');
    }, 3000);

    return () => clearTimeout(timer);
  }, [navigation]);

  return (
    <LinearGradient colors={['#1e3a8a', '#3b82f6', '#6366f1']} style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#1e3a8a" />
      
      <View style={styles.content}>
        {/* App Icon */}
        <View style={styles.iconContainer}>
          <Icon name="trending-up" size={80} color="#fff" />
        </View>

        {/* App Title */}
        <Text style={styles.title}>Chart Analysis Pro</Text>
        <Text style={styles.subtitle}>AI-Powered Trading Insights</Text>

        {/* Loading Animation */}
        <View style={styles.loaderContainer}>
          <AnimatedLoader
            visible={true}
            overlayColor="transparent"
            source={require('../assets/splash-loader.json')}
            animationStyle={styles.lottieAnimation}
            speed={1}
          />
          <Text style={styles.loadingText}>Initializing AI Engine...</Text>
        </View>

        {/* Version Info */}
        <View style={styles.footer}>
          <Text style={styles.version}>Version 1.0.0</Text>
          <Text style={styles.copyright}>© 2024 Trading Analysis</Text>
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
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 40,
  },
  iconContainer: {
    backgroundColor: 'rgba(255, 255, 255, 0.1)',
    borderRadius: 60,
    padding: 40,
    marginBottom: 40,
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#fff',
    textAlign: 'center',
    marginBottom: 10,
  },
  subtitle: {
    fontSize: 18,
    color: 'rgba(255, 255, 255, 0.8)',
    textAlign: 'center',
    marginBottom: 60,
  },
  loaderContainer: {
    alignItems: 'center',
    marginBottom: 80,
  },
  lottieAnimation: {
    width: 100,
    height: 100,
    marginBottom: 20,
  },
  loadingText: {
    fontSize: 16,
    color: 'rgba(255, 255, 255, 0.9)',
    textAlign: 'center',
  },
  footer: {
    position: 'absolute',
    bottom: 50,
    alignItems: 'center',
  },
  version: {
    fontSize: 14,
    color: 'rgba(255, 255, 255, 0.7)',
    marginBottom: 5,
  },
  copyright: {
    fontSize: 12,
    color: 'rgba(255, 255, 255, 0.5)',
  },
});

export default SplashScreen;
