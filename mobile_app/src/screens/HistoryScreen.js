import React, {useState, useEffect, useCallback} from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  Image,
  RefreshControl,
  Alert,
  Dimensions,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import AsyncStorage from '@react-native-async-storage/async-storage';
import {showMessage} from 'react-native-flash-message';
import {useFocusEffect} from '@react-navigation/native';

const {width} = Dimensions.get('window');

const HistoryScreen = ({navigation}) => {
  const [analyses, setAnalyses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useFocusEffect(
    useCallback(() => {
      loadAnalyses();
    }, [])
  );

  const loadAnalyses = async () => {
    try {
      setLoading(true);
      const savedAnalyses = await AsyncStorage.getItem('chartAnalyses');
      const parsedAnalyses = savedAnalyses ? JSON.parse(savedAnalyses) : [];
      setAnalyses(parsedAnalyses);
    } catch (error) {
      console.error('Error loading analyses:', error);
      showMessage({
        message: 'Load Error',
        description: 'Could not load analysis history',
        type: 'danger',
      });
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = useCallback(async () => {
    setRefreshing(true);
    await loadAnalyses();
    setRefreshing(false);
  }, []);

  const deleteAnalysis = async (id) => {
    Alert.alert(
      'Delete Analysis',
      'Are you sure you want to delete this analysis?',
      [
        {text: 'Cancel', style: 'cancel'},
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => {
            try {
              const updatedAnalyses = analyses.filter(analysis => analysis.id !== id);
              await AsyncStorage.setItem('chartAnalyses', JSON.stringify(updatedAnalyses));
              setAnalyses(updatedAnalyses);
              
              showMessage({
                message: 'Deleted',
                description: 'Analysis deleted successfully',
                type: 'success',
              });
            } catch (error) {
              console.error('Error deleting analysis:', error);
              showMessage({
                message: 'Delete Error',
                description: 'Could not delete analysis',
                type: 'danger',
              });
            }
          },
        },
      ]
    );
  };

  const clearAllAnalyses = async () => {
    Alert.alert(
      'Clear All History',
      'Are you sure you want to delete all analysis history? This cannot be undone.',
      [
        {text: 'Cancel', style: 'cancel'},
        {
          text: 'Clear All',
          style: 'destructive',
          onPress: async () => {
            try {
              await AsyncStorage.removeItem('chartAnalyses');
              setAnalyses([]);
              
              showMessage({
                message: 'Cleared',
                description: 'All analysis history cleared',
                type: 'success',
              });
            } catch (error) {
              console.error('Error clearing analyses:', error);
              showMessage({
                message: 'Clear Error',
                description: 'Could not clear history',
                type: 'danger',
              });
            }
          },
        },
      ]
    );
  };

  const viewAnalysis = (analysis) => {
    navigation.navigate('Result', {
      analysisResult: analysis.result,
      imageData: {uri: analysis.imageUri},
    });
  };

  const getSentimentColor = (sentiment) => {
    switch (sentiment?.toLowerCase()) {
      case 'bullish':
        return '#10b981';
      case 'bearish':
        return '#ef4444';
      default:
        return '#6b7280';
    }
  };

  const getSentimentIcon = (sentiment) => {
    switch (sentiment?.toLowerCase()) {
      case 'bullish':
        return 'trending-up';
      case 'bearish':
        return 'trending-down';
      default:
        return 'trending-flat';
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const formatPercentage = (value) => {
    return `${Math.round(value * 100)}%`;
  };

  const renderAnalysisItem = ({item}) => {
    const sentiment = item.result?.trading_signals?.overall_sentiment || 'neutral';
    const confidence = item.result?.trading_signals?.confidence || 0;
    const action = item.result?.recommendations?.primary_action || 'hold';

    return (
      <TouchableOpacity
        style={styles.analysisCard}
        onPress={() => viewAnalysis(item)}
        activeOpacity={0.7}>
        
        {/* Image and Basic Info */}
        <View style={styles.cardHeader}>
          <Image source={{uri: item.imageUri}} style={styles.thumbnailImage} />
          
          <View style={styles.analysisInfo}>
            <Text style={styles.analysisDate}>{formatDate(item.timestamp)}</Text>
            
            <View style={styles.sentimentContainer}>
              <Icon
                name={getSentimentIcon(sentiment)}
                size={18}
                color={getSentimentColor(sentiment)}
              />
              <Text style={[styles.sentimentText, {color: getSentimentColor(sentiment)}]}>
                {sentiment.toUpperCase()}
              </Text>
            </View>
            
            <Text style={styles.confidenceText}>
              {formatPercentage(confidence)} confidence
            </Text>
          </View>

          <View style={styles.cardActions}>
            <TouchableOpacity
              style={styles.actionButton}
              onPress={() => viewAnalysis(item)}>
              <Icon name="visibility" size={20} color="#3b82f6" />
            </TouchableOpacity>
            
            <TouchableOpacity
              style={styles.actionButton}
              onPress={() => deleteAnalysis(item.id)}>
              <Icon name="delete" size={20} color="#ef4444" />
            </TouchableOpacity>
          </View>
        </View>

        {/* Quick Summary */}
        <View style={styles.summaryContainer}>
          <View style={styles.summaryItem}>
            <Text style={styles.summaryLabel}>Action</Text>
            <View style={[styles.actionBadge, {backgroundColor: getSentimentColor(sentiment)}]}>
              <Text style={styles.actionText}>{action.toUpperCase()}</Text>
            </View>
          </View>

          {item.result?.recommendations?.key_levels?.support && (
            <View style={styles.summaryItem}>
              <Text style={styles.summaryLabel}>Support</Text>
              <Text style={styles.summaryValue}>
                ${item.result.recommendations.key_levels.support.toFixed(2)}
              </Text>
            </View>
          )}

          {item.result?.recommendations?.key_levels?.resistance && (
            <View style={styles.summaryItem}>
              <Text style={styles.summaryLabel}>Resistance</Text>
              <Text style={styles.summaryValue}>
                ${item.result.recommendations.key_levels.resistance.toFixed(2)}
              </Text>
            </View>
          )}
        </View>
      </TouchableOpacity>
    );
  };

  const renderEmptyState = () => (
    <View style={styles.emptyContainer}>
      <Icon name="history" size={80} color="#cbd5e1" />
      <Text style={styles.emptyTitle}>No Analysis History</Text>
      <Text style={styles.emptySubtitle}>
        Start analyzing charts to see your history here
      </Text>
      <TouchableOpacity
        style={styles.analyzeButton}
        onPress={() => navigation.navigate('Camera')}>
        <Icon name="add-a-photo" size={20} color="#fff" />
        <Text style={styles.analyzeButtonText}>Analyze Your First Chart</Text>
      </TouchableOpacity>
    </View>
  );

  const renderHeader = () => (
    <View style={styles.headerContainer}>
      <View style={styles.headerInfo}>
        <Text style={styles.headerTitle}>Analysis History</Text>
        <Text style={styles.headerSubtitle}>{analyses.length} analyses saved</Text>
      </View>
      
      {analyses.length > 0 && (
        <TouchableOpacity
          style={styles.clearButton}
          onPress={clearAllAnalyses}>
          <Icon name="clear-all" size={20} color="#ef4444" />
          <Text style={styles.clearButtonText}>Clear All</Text>
        </TouchableOpacity>
      )}
    </View>
  );

  return (
    <View style={styles.container}>
      {analyses.length > 0 ? (
        <FlatList
          data={analyses}
          keyExtractor={(item) => item.id}
          renderItem={renderAnalysisItem}
          showsVerticalScrollIndicator={false}
          ListHeaderComponent={renderHeader}
          contentContainerStyle={styles.listContainer}
          refreshControl={
            <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
          }
        />
      ) : (
        <View style={styles.container}>
          {renderHeader()}
          {!loading && renderEmptyState()}
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  listContainer: {
    padding: 20,
  },
  headerContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 20,
  },
  headerInfo: {
    flex: 1,
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 4,
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#6b7280',
  },
  clearButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fef2f2',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 20,
  },
  clearButtonText: {
    fontSize: 14,
    color: '#ef4444',
    marginLeft: 4,
    fontWeight: '500',
  },
  analysisCard: {
    backgroundColor: '#fff',
    borderRadius: 15,
    padding: 16,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 2},
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
  },
  cardHeader: {
    flexDirection: 'row',
    marginBottom: 12,
  },
  thumbnailImage: {
    width: 60,
    height: 60,
    borderRadius: 8,
    resizeMode: 'cover',
    backgroundColor: '#f3f4f6',
  },
  analysisInfo: {
    flex: 1,
    marginLeft: 12,
    justifyContent: 'space-between',
  },
  analysisDate: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  sentimentContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  sentimentText: {
    fontSize: 14,
    fontWeight: 'bold',
    marginLeft: 6,
  },
  confidenceText: {
    fontSize: 12,
    color: '#6b7280',
  },
  cardActions: {
    flexDirection: 'row',
  },
  actionButton: {
    padding: 8,
    marginLeft: 4,
  },
  summaryContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: '#f3f4f6',
  },
  summaryItem: {
    alignItems: 'center',
    flex: 1,
  },
  summaryLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  actionBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
  },
  actionText: {
    fontSize: 12,
    color: '#fff',
    fontWeight: 'bold',
  },
  summaryValue: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 40,
  },
  emptyTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#4b5563',
    marginTop: 20,
    marginBottom: 8,
  },
  emptySubtitle: {
    fontSize: 16,
    color: '#6b7280',
    textAlign: 'center',
    lineHeight: 24,
    marginBottom: 30,
  },
  analyzeButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#10b981',
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 25,
  },
  analyzeButtonText: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#fff',
    marginLeft: 8,
  },
});

export default HistoryScreen;
