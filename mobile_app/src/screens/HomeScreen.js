import React from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  StatusBar,
  Dimensions,
  Image,
} from 'react-native';
import LinearGradient from 'react-native-linear-gradient';
import Icon from 'react-native-vector-icons/MaterialIcons';

const {width, height} = Dimensions.get('window');

const HomeScreen = ({navigation}) => {
  const handleAnalyzeChart = () => {
    navigation.navigate('Camera');
  };

  const handleViewHistory = () => {
    navigation.navigate('History');
  };

  const handleAbout = () => {
    // Future implementation for about/settings
  };

  return (
    <View style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#1e3a8a" />
      
      {/* Header Section */}
      <LinearGradient
        colors={['#1e3a8a', '#3b82f6']}
        style={styles.header}>
        <View style={styles.headerContent}>
          <Icon name="trending-up" size={50} color="#fff" />
          <Text style={styles.title}>Chart Analysis Pro</Text>
          <Text style={styles.subtitle}>
            AI-Powered Trading Chart Analysis
          </Text>
        </View>
      </LinearGradient>

      {/* Main Content */}
      <View style={styles.content}>
        <Text style={styles.description}>
          Upload a screenshot of your trading chart and get instant AI-powered
          analysis with entry points, exit signals, and risk management advice.
        </Text>

        {/* Main Action Buttons */}
        <View style={styles.buttonContainer}>
          <TouchableOpacity
            style={[styles.button, styles.primaryButton]}
            onPress={handleAnalyzeChart}
            activeOpacity={0.8}>
            <LinearGradient
              colors={['#10b981', '#059669']}
              style={styles.buttonGradient}>
              <Icon name="camera-alt" size={30} color="#fff" />
              <Text style={styles.buttonText}>Analyze Chart</Text>
              <Text style={styles.buttonSubtext}>Upload & Get Insights</Text>
            </LinearGradient>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.button, styles.secondaryButton]}
            onPress={handleViewHistory}
            activeOpacity={0.8}>
            <View style={styles.secondaryButtonContent}>
              <Icon name="history" size={30} color="#1e3a8a" />
              <Text style={[styles.buttonText, {color: '#1e3a8a'}]}>
                View History
              </Text>
              <Text style={[styles.buttonSubtext, {color: '#6b7280'}]}>
                Past Analyses
              </Text>
            </View>
          </TouchableOpacity>
        </View>

        {/* Features Section */}
        <View style={styles.featuresContainer}>
          <Text style={styles.featuresTitle}>Key Features</Text>
          
          <View style={styles.featuresList}>
            <View style={styles.featureItem}>
              <Icon name="search" size={24} color="#10b981" />
              <Text style={styles.featureText}>Pattern Recognition</Text>
            </View>
            
            <View style={styles.featureItem}>
              <Icon name="trending-up" size={24} color="#10b981" />
              <Text style={styles.featureText}>Trend Analysis</Text>
            </View>
            
            <View style={styles.featureItem}>
              <Icon name="security" size={24} color="#10b981" />
              <Text style={styles.featureText}>Risk Management</Text>
            </View>
            
            <View style={styles.featureItem}>
              <Icon name="access-time" size={24} color="#10b981" />
              <Text style={styles.featureText}>Real-time Signals</Text>
            </View>
          </View>
        </View>
      </View>

      {/* Bottom Navigation */}
      <View style={styles.bottomNav}>
        <TouchableOpacity style={styles.navItem} onPress={handleAbout}>
          <Icon name="info" size={20} color="#6b7280" />
          <Text style={styles.navText}>About</Text>
        </TouchableOpacity>
        
        <TouchableOpacity style={styles.navItem}>
          <Icon name="settings" size={20} color="#6b7280" />
          <Text style={styles.navText}>Settings</Text>
        </TouchableOpacity>
        
        <TouchableOpacity style={styles.navItem}>
          <Icon name="help" size={20} color="#6b7280" />
          <Text style={styles.navText}>Help</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  header: {
    paddingTop: 20,
    paddingBottom: 30,
    paddingHorizontal: 20,
  },
  headerContent: {
    alignItems: 'center',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
    marginTop: 10,
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 16,
    color: '#cbd5e1',
    marginTop: 5,
    textAlign: 'center',
  },
  content: {
    flex: 1,
    paddingHorizontal: 20,
    paddingTop: 30,
  },
  description: {
    fontSize: 16,
    color: '#4b5563',
    textAlign: 'center',
    lineHeight: 24,
    marginBottom: 30,
  },
  buttonContainer: {
    marginBottom: 40,
  },
  button: {
    height: 80,
    borderRadius: 15,
    marginBottom: 15,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
  },
  primaryButton: {
    overflow: 'hidden',
  },
  buttonGradient: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 20,
  },
  secondaryButton: {
    backgroundColor: '#fff',
    borderWidth: 2,
    borderColor: '#e5e7eb',
  },
  secondaryButtonContent: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 20,
  },
  buttonText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginLeft: 15,
  },
  buttonSubtext: {
    fontSize: 12,
    color: '#cbd5e1',
    marginLeft: 10,
  },
  featuresContainer: {
    backgroundColor: '#fff',
    borderRadius: 15,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
  },
  featuresTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 20,
    textAlign: 'center',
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
    marginBottom: 15,
  },
  featureText: {
    fontSize: 14,
    color: '#4b5563',
    marginLeft: 10,
    fontWeight: '500',
  },
  bottomNav: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    backgroundColor: '#fff',
    paddingVertical: 15,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  navItem: {
    alignItems: 'center',
  },
  navText: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 5,
  },
});

export default HomeScreen;
