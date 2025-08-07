import React from 'react';
import {NavigationContainer} from '@react-navigation/native';
import {createStackNavigator} from '@react-navigation/stack';
import {SafeAreaProvider} from 'react-native-safe-area-context';
import FlashMessage from 'react-native-flash-message';

// Screens
import SplashScreen from './src/screens/SplashScreen';
import HomeScreen from './src/screens/HomeScreen';
import CameraScreen from './src/screens/CameraScreen';
import AnalysisScreen from './src/screens/AnalysisScreen';
import ResultScreen from './src/screens/ResultScreen';
import HistoryScreen from './src/screens/HistoryScreen';

const Stack = createStackNavigator();

const App = () => {
  return (
    <SafeAreaProvider>
      <NavigationContainer>
        <Stack.Navigator
          initialRouteName="Splash"
          screenOptions={{
            headerStyle: {
              backgroundColor: '#1e3a8a',
            },
            headerTintColor: '#fff',
            headerTitleStyle: {
              fontWeight: 'bold',
            },
          }}>
          <Stack.Screen 
            name="Splash" 
            component={SplashScreen}
            options={{headerShown: false}}
          />
          <Stack.Screen 
            name="Home" 
            component={HomeScreen}
            options={{title: 'Chart Analysis Pro'}}
          />
          <Stack.Screen 
            name="Camera" 
            component={CameraScreen}
            options={{title: 'Upload Chart'}}
          />
          <Stack.Screen 
            name="Analysis" 
            component={AnalysisScreen}
            options={{title: 'Analyzing...'}}
          />
          <Stack.Screen 
            name="Result" 
            component={ResultScreen}
            options={{title: 'Analysis Result'}}
          />
          <Stack.Screen 
            name="History" 
            component={HistoryScreen}
            options={{title: 'Analysis History'}}
          />
        </Stack.Navigator>
      </NavigationContainer>
      <FlashMessage position="top" />
    </SafeAreaProvider>
  );
};

export default App;
