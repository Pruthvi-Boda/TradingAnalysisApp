import React, {useState} from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  Alert,
  Image,
  ScrollView,
  Dimensions,
} from 'react-native';
import {launchImageLibrary, launchCamera} from 'react-native-image-picker';
import DocumentPicker from 'react-native-document-picker';
import Icon from 'react-native-vector-icons/MaterialIcons';
import LinearGradient from 'react-native-linear-gradient';
import {showMessage} from 'react-native-flash-message';

const {width} = Dimensions.get('window');

const CameraScreen = ({navigation}) => {
  const [selectedImage, setSelectedImage] = useState(null);
  const [isUploading, setIsUploading] = useState(false);

  const showImagePicker = () => {
    Alert.alert(
      'Select Image Source',
      'Choose how you want to upload your chart image',
      [
        {text: 'Camera', onPress: openCamera},
        {text: 'Gallery', onPress: openGallery},
        {text: 'Files', onPress: openDocumentPicker},
        {text: 'Cancel', style: 'cancel'},
      ],
      {cancelable: true},
    );
  };

  const openCamera = () => {
    const options = {
      mediaType: 'photo',
      includeBase64: false,
      maxHeight: 2000,
      maxWidth: 2000,
      quality: 0.8,
    };

    launchCamera(options, response => {
      if (response.didCancel || response.error) {
        showMessage({
          message: 'Camera Error',
          description: response.error || 'Camera was cancelled',
          type: 'warning',
        });
        return;
      }

      if (response.assets && response.assets[0]) {
        setSelectedImage(response.assets[0]);
        showMessage({
          message: 'Image Captured',
          description: 'Chart image captured successfully',
          type: 'success',
        });
      }
    });
  };

  const openGallery = () => {
    const options = {
      mediaType: 'photo',
      includeBase64: false,
      maxHeight: 2000,
      maxWidth: 2000,
      quality: 0.8,
      selectionLimit: 1,
    };

    launchImageLibrary(options, response => {
      if (response.didCancel || response.error) {
        showMessage({
          message: 'Gallery Error',
          description: response.error || 'Gallery selection was cancelled',
          type: 'warning',
        });
        return;
      }

      if (response.assets && response.assets[0]) {
        setSelectedImage(response.assets[0]);
        showMessage({
          message: 'Image Selected',
          description: 'Chart image selected successfully',
          type: 'success',
        });
      }
    });
  };

  const openDocumentPicker = async () => {
    try {
      const result = await DocumentPicker.pick({
        type: [DocumentPicker.types.images],
        copyTo: 'cachesDirectory',
      });

      if (result && result[0]) {
        const imageAsset = {
          uri: result[0].fileCopyUri || result[0].uri,
          fileName: result[0].name,
          fileSize: result[0].size,
          type: result[0].type,
        };
        
        setSelectedImage(imageAsset);
        showMessage({
          message: 'File Selected',
          description: 'Chart file selected successfully',
          type: 'success',
        });
      }
    } catch (err) {
      if (DocumentPicker.isCancel(err)) {
        showMessage({
          message: 'File Selection Cancelled',
          type: 'info',
        });
      } else {
        showMessage({
          message: 'File Selection Error',
          description: err.message,
          type: 'danger',
        });
      }
    }
  };

  const analyzeChart = () => {
    if (!selectedImage) {
      showMessage({
        message: 'No Image Selected',
        description: 'Please select a chart image first',
        type: 'warning',
      });
      return;
    }

    setIsUploading(true);
    
    // Navigate to analysis screen with image data
    navigation.navigate('Analysis', {
      imageData: selectedImage,
    });
  };

  const clearImage = () => {
    setSelectedImage(null);
    showMessage({
      message: 'Image Cleared',
      type: 'info',
    });
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      <View style={styles.content}>
        {/* Upload Section */}
        <View style={styles.uploadSection}>
          <Text style={styles.title}>Upload Chart Image</Text>
          <Text style={styles.subtitle}>
            Select a screenshot of your trading chart for AI analysis
          </Text>

          {!selectedImage ? (
            <TouchableOpacity
              style={styles.uploadArea}
              onPress={showImagePicker}
              activeOpacity={0.7}>
              <Icon name="cloud-upload" size={80} color="#cbd5e1" />
              <Text style={styles.uploadText}>
                Tap to select chart image
              </Text>
              <Text style={styles.uploadSubtext}>
                Camera • Gallery • Files
              </Text>
            </TouchableOpacity>
          ) : (
            <View style={styles.imageContainer}>
              <Image source={{uri: selectedImage.uri}} style={styles.previewImage} />
              
              <View style={styles.imageInfo}>
                <Text style={styles.imageInfoTitle}>Selected Image</Text>
                <Text style={styles.imageInfoText}>
                  {selectedImage.fileName || 'chart_image.jpg'}
                </Text>
                {selectedImage.fileSize && (
                  <Text style={styles.imageInfoText}>
                    Size: {formatFileSize(selectedImage.fileSize)}
                  </Text>
                )}
              </View>

              <View style={styles.imageActions}>
                <TouchableOpacity
                  style={styles.changeImageButton}
                  onPress={showImagePicker}>
                  <Icon name="edit" size={16} color="#6b7280" />
                  <Text style={styles.changeImageText}>Change Image</Text>
                </TouchableOpacity>
                
                <TouchableOpacity
                  style={styles.clearImageButton}
                  onPress={clearImage}>
                  <Icon name="clear" size={16} color="#ef4444" />
                  <Text style={styles.clearImageText}>Clear</Text>
                </TouchableOpacity>
              </View>
            </View>
          )}
        </View>

        {/* Tips Section */}
        <View style={styles.tipsSection}>
          <Text style={styles.tipsTitle}>📸 Tips for Best Results</Text>
          
          <View style={styles.tipsList}>
            <View style={styles.tipItem}>
              <Icon name="check-circle" size={16} color="#10b981" />
              <Text style={styles.tipText}>Ensure chart is clearly visible</Text>
            </View>
            
            <View style={styles.tipItem}>
              <Icon name="check-circle" size={16} color="#10b981" />
              <Text style={styles.tipText}>Include price levels and timeframes</Text>
            </View>
            
            <View style={styles.tipItem}>
              <Icon name="check-circle" size={16} color="#10b981" />
              <Text style={styles.tipText}>Avoid blurry or dark images</Text>
            </View>
            
            <View style={styles.tipItem}>
              <Icon name="check-circle" size={16} color="#10b981" />
              <Text style={styles.tipText}>Include volume bars if possible</Text>
            </View>
          </View>
        </View>

        {/* Analyze Button */}
        {selectedImage && (
          <TouchableOpacity
            style={styles.analyzeButton}
            onPress={analyzeChart}
            disabled={isUploading}
            activeOpacity={0.8}>
            <LinearGradient
              colors={['#10b981', '#059669']}
              style={styles.analyzeButtonGradient}>
              <Icon 
                name={isUploading ? "hourglass-empty" : "analytics"} 
                size={24} 
                color="#fff" 
              />
              <Text style={styles.analyzeButtonText}>
                {isUploading ? 'Processing...' : 'Analyze Chart'}
              </Text>
            </LinearGradient>
          </TouchableOpacity>
        )}
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  content: {
    padding: 20,
  },
  uploadSection: {
    marginBottom: 30,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: '#6b7280',
    marginBottom: 20,
    lineHeight: 24,
  },
  uploadArea: {
    backgroundColor: '#fff',
    borderRadius: 15,
    borderWidth: 2,
    borderColor: '#e5e7eb',
    borderStyle: 'dashed',
    paddingVertical: 60,
    alignItems: 'center',
    justifyContent: 'center',
  },
  uploadText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#4b5563',
    marginTop: 15,
  },
  uploadSubtext: {
    fontSize: 14,
    color: '#9ca3af',
    marginTop: 5,
  },
  imageContainer: {
    backgroundColor: '#fff',
    borderRadius: 15,
    padding: 15,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
  },
  previewImage: {
    width: '100%',
    height: 200,
    borderRadius: 10,
    resizeMode: 'contain',
    backgroundColor: '#f3f4f6',
  },
  imageInfo: {
    marginTop: 15,
    paddingTop: 15,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  imageInfoTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 5,
  },
  imageInfoText: {
    fontSize: 14,
    color: '#6b7280',
    marginBottom: 2,
  },
  imageActions: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 15,
  },
  changeImageButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f3f4f6',
    paddingHorizontal: 15,
    paddingVertical: 8,
    borderRadius: 20,
  },
  changeImageText: {
    fontSize: 14,
    color: '#6b7280',
    marginLeft: 5,
    fontWeight: '500',
  },
  clearImageButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fef2f2',
    paddingHorizontal: 15,
    paddingVertical: 8,
    borderRadius: 20,
  },
  clearImageText: {
    fontSize: 14,
    color: '#ef4444',
    marginLeft: 5,
    fontWeight: '500',
  },
  tipsSection: {
    backgroundColor: '#fff',
    borderRadius: 15,
    padding: 20,
    marginBottom: 30,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
  },
  tipsTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 15,
  },
  tipsList: {},
  tipItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  tipText: {
    fontSize: 14,
    color: '#4b5563',
    marginLeft: 10,
    flex: 1,
  },
  analyzeButton: {
    borderRadius: 15,
    overflow: 'hidden',
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
  },
  analyzeButtonGradient: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 16,
    paddingHorizontal: 20,
  },
  analyzeButtonText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginLeft: 10,
  },
});

export default CameraScreen;
