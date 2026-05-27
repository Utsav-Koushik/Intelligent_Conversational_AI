import os
import numpy as np
from sklearn.mixture import GaussianMixture
import librosa
from config import settings

class VoiceBiometrics:
    def __init__(self):
        self.profiles = {}
        self.load_profiles()
        
    def load_profiles(self):
        """Load existing voice profiles"""
        os.makedirs(settings.VOICE_PROFILES_DIR, exist_ok=True)
        for filename in os.listdir(settings.VOICE_PROFILES_DIR):
            if filename.endswith('.gmm'):
                user_id = filename.split('.')[0]
                self.profiles[user_id] = GaussianMixture()
                self.profiles[user_id].weights_ = np.load(
                    os.path.join(settings.VOICE_PROFILES_DIR, f"{user_id}_weights.npy")
                )
                self.profiles[user_id].means_ = np.load(
                    os.path.join(settings.VOICE_PROFILES_DIR, f"{user_id}_means.npy")
                )
                self.profiles[user_id].covariances_ = np.load(
                    os.path.join(settings.VOICE_PROFILES_DIR, f"{user_id}_covs.npy")
                )
                self.profiles[user_id].precisions_cholesky_ = np.load(
                    os.path.join(settings.VOICE_PROFILES_DIR, f"{user_id}_precs.npy")
                )
                
    def extract_features(self, audio_file):
        """Extract MFCC features from audio"""
        y, sr = librosa.load(audio_file, sr=16000)
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
        return mfccs.T
        
    def create_voice_profile(self, user_id, audio_samples):
        """Create a voice profile from multiple samples"""
        features = []
        for sample in audio_samples:
            mfcc = self.extract_features(sample)
            features.append(mfcc)
            
        features = np.vstack(features)
        gmm = GaussianMixture(n_components=16, max_iter=200, covariance_type='diag')
        gmm.fit(features)
        
        # Save the model
        self.profiles[user_id] = gmm
        np.save(os.path.join(settings.VOICE_PROFILES_DIR, f"{user_id}_weights.npy"), gmm.weights_)
        np.save(os.path.join(settings.VOICE_PROFILES_DIR, f"{user_id}_means.npy"), gmm.means_)
        np.save(os.path.join(settings.VOICE_PROFILES_DIR, f"{user_id}_covs.npy"), gmm.covariances_)
        np.save(os.path.join(settings.VOICE_PROFILES_DIR, f"{user_id}_precs.npy"), gmm.precisions_cholesky_)
        
    def identify_speaker(self, audio_file):
        """Identify speaker from audio sample"""
        features = self.extract_features(audio_file)
        
        max_score = -float('inf')
        best_match = None
        
        for user_id, gmm in self.profiles.items():
            score = gmm.score(features)
            if score > max_score:
                max_score = score
                best_match = user_id
                
        # Threshold for positive identification
        if max_score > -10:  # Adjust based on your data
            return best_match
        return None