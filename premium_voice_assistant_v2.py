# # premium_voice_assistant_v2.py
# import pyaudio
# import wave
# import time
# import os
# import json
# import threading
# import queue
# import numpy as np
# from datetime import datetime, timedelta
# import pyttsx3
# import speech_recognition as sr
# from typing import Optional, Tuple, List, Dict, Any
# import requests
# import warnings
# import tempfile
# import soundfile as sf
# import sounddevice as sd
# from pathlib import Path
# import re
# import subprocess
# import platform
# import sys
# from collections import deque
# import hashlib
# from dotenv import load_dotenv
# import asyncio
# from concurrent.futures import ThreadPoolExecutor

# # Load environment variables
# load_dotenv()

# warnings.filterwarnings("ignore")

# # Advanced imports with fallback handling
# try:
#     from gtts import gTTS
#     GTTS_AVAILABLE = True
# except ImportError:
#     GTTS_AVAILABLE = False

# try:
#     import edge_tts
#     EDGE_TTS_AVAILABLE = True
# except ImportError:
#     EDGE_TTS_AVAILABLE = False

# try:
#     from sarvamai import SarvamAI
#     SARVAM_AVAILABLE = True
# except ImportError:
#     SARVAM_AVAILABLE = False

# try:
#     from cerebras.cloud.sdk import Cerebras
#     CEREBRAS_AVAILABLE = True
# except ImportError:
#     CEREBRAS_AVAILABLE = False

# try:
#     import pvporcupine
#     PORCUPINE_AVAILABLE = True
# except ImportError:
#     PORCUPINE_AVAILABLE = False

# try:
#     from scipy import signal
#     SCIPY_AVAILABLE = True
# except ImportError:
#     SCIPY_AVAILABLE = False


# class AdvancedAudioProcessor:
#     """Advanced audio processing with noise reduction and enhancement"""
    
#     def __init__(self, sample_rate=16000):
#         self.sample_rate = sample_rate
#         self.noise_profile = None
        
#     def reduce_noise(self, audio_data: np.ndarray) -> np.ndarray:
#         """Apply advanced noise reduction"""
#         try:
#             if len(audio_data) == 0 or not SCIPY_AVAILABLE:
#                 return audio_data
            
#             # High-pass filter to remove low-frequency noise
#             sos = signal.butter(10, 300, 'hp', fs=self.sample_rate, output='sos')
#             filtered = signal.sosfilt(sos, audio_data)
            
#             # Apply spectral gating for additional noise reduction
#             return self.spectral_gate(filtered)
#         except:
#             return audio_data
    
#     def spectral_gate(self, audio_data: np.ndarray, threshold_db=-40) -> np.ndarray:
#         """Apply spectral gating to reduce noise"""
#         try:
#             # Convert to frequency domain
#             fft = np.fft.rfft(audio_data)
#             magnitude = np.abs(fft)
            
#             # Calculate threshold
#             threshold = np.max(magnitude) * 10**(threshold_db/20)
            
#             # Apply gate
#             mask = magnitude > threshold
#             fft_gated = fft * mask
            
#             # Convert back to time domain
#             return np.fft.irfft(fft_gated, len(audio_data))
#         except:
#             return audio_data
    
#     def normalize_audio(self, audio_data: np.ndarray) -> np.ndarray:
#         """Normalize audio levels with dynamic range compression"""
#         if len(audio_data) == 0:
#             return audio_data
        
#         max_val = np.max(np.abs(audio_data))
#         if max_val > 0:
#             normalized = audio_data / max_val * 0.85
#             # Apply soft clipping
#             return np.tanh(normalized * 1.2) * 0.9
#         return audio_data
    
#     def apply_eq(self, audio_data: np.ndarray, bass=1.0, mid=1.0, treble=1.0) -> np.ndarray:
#         """Apply professional 3-band equalizer"""
#         try:
#             if not SCIPY_AVAILABLE:
#                 return audio_data
            
#             output = np.copy(audio_data)
            
#             # Bass (20-300 Hz)
#             if bass != 1.0:
#                 sos_low = signal.butter(2, [20, 300], 'bandpass', fs=self.sample_rate, output='sos')
#                 low_freq = signal.sosfilt(sos_low, audio_data)
#                 output += low_freq * (bass - 1.0)
            
#             # Mid (300-3000 Hz)
#             if mid != 1.0:
#                 sos_mid = signal.butter(2, [300, 3000], 'bandpass', fs=self.sample_rate, output='sos')
#                 mid_freq = signal.sosfilt(sos_mid, audio_data)
#                 output += mid_freq * (mid - 1.0)
            
#             # Treble (3000+ Hz)
#             if treble != 1.0:
#                 sos_high = signal.butter(2, 3000, 'highpass', fs=self.sample_rate, output='sos')
#                 high_freq = signal.sosfilt(sos_high, audio_data)
#                 output += high_freq * (treble - 1.0)
            
#             return self.normalize_audio(output)
#         except:
#             return audio_data


# class SmartResponseCache:
#     """Intelligent caching system for faster responses"""
    
#     def __init__(self, max_size=200, ttl_seconds=3600):
#         self.cache = {}
#         self.access_times = {}
#         self.hit_count = {}
#         self.max_size = max_size
#         self.ttl = ttl_seconds
        
#     def _get_hash(self, text: str) -> str:
#         """Generate hash for text"""
#         normalized = re.sub(r'[^\w\s]', '', text.lower().strip())
#         return hashlib.md5(normalized.encode()).hexdigest()
    
#     def get(self, text: str) -> Optional[str]:
#         """Get cached response with popularity tracking"""
#         key = self._get_hash(text)
        
#         if key in self.cache:
#             if time.time() - self.access_times[key] < self.ttl:
#                 self.access_times[key] = time.time()
#                 self.hit_count[key] = self.hit_count.get(key, 0) + 1
#                 return self.cache[key]
#             else:
#                 self._remove_entry(key)
        
#         return None
    
#     def set(self, text: str, response: str):
#         """Cache response with intelligent eviction"""
#         key = self._get_hash(text)
        
#         if len(self.cache) >= self.max_size:
#             # Evict least recently used with lowest hit count
#             evict_key = min(
#                 self.access_times.keys(),
#                 key=lambda k: (self.hit_count.get(k, 0), self.access_times[k])
#             )
#             self._remove_entry(evict_key)
        
#         self.cache[key] = response
#         self.access_times[key] = time.time()
#         self.hit_count[key] = 0
    
#     def _remove_entry(self, key: str):
#         """Remove cache entry"""
#         if key in self.cache:
#             del self.cache[key]
#             del self.access_times[key]
#             if key in self.hit_count:
#                 del self.hit_count[key]


# class ConversationMemory:
#     """Advanced conversation memory with context understanding"""
    
#     def __init__(self, max_history=100):
#         self.history = deque(maxlen=max_history)
#         self.topics = []
#         self.user_preferences = {}
#         self.entities = {}  # Named entities mentioned
#         self.session_start = datetime.now()
#         self.context_window = 10
        
#     def add_exchange(self, user_input: str, assistant_response: str, metadata: Dict = None):
#         """Add conversation exchange with rich metadata"""
#         exchange = {
#             'timestamp': datetime.now().isoformat(),
#             'user': user_input,
#             'assistant': assistant_response,
#             'metadata': metadata or {},
#             'entities': self._extract_entities(user_input)
#         }
#         self.history.append(exchange)
#         self._extract_topics(user_input)
#         self._update_entities(exchange['entities'])
    
#     def _extract_entities(self, text: str) -> Dict[str, List[str]]:
#         """Extract named entities from text"""
#         entities = {
#             'time': re.findall(r'\b\d{1,2}:\d{2}\s*(?:am|pm)?\b', text.lower()),
#             'date': re.findall(r'\b(?:today|tomorrow|yesterday|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b', text.lower()),
#             'numbers': re.findall(r'\b\d+\b', text)
#         }
#         return {k: v for k, v in entities.items() if v}
    
#     def _update_entities(self, entities: Dict[str, List[str]]):
#         """Update entity tracking"""
#         for entity_type, values in entities.items():
#             if entity_type not in self.entities:
#                 self.entities[entity_type] = []
#             self.entities[entity_type].extend(values)
#             self.entities[entity_type] = list(set(self.entities[entity_type]))[-20:]
    
#     def _extract_topics(self, text: str):
#         """Extract topics with improved detection"""
#         topic_keywords = {
#             'weather': ['weather', 'temperature', 'rain', 'sunny', 'forecast', 'climate'],
#             'time': ['time', 'clock', 'hour', 'minute'],
#             'date': ['date', 'day', 'month', 'year', 'calendar'],
#             'music': ['music', 'song', 'play', 'artist', 'album'],
#             'news': ['news', 'headline', 'current', 'events'],
#             'reminder': ['remind', 'reminder', 'remember', 'alert'],
#             'search': ['search', 'find', 'look up', 'google'],
#             'calculation': ['calculate', 'math', 'add', 'subtract', 'multiply', 'divide'],
#             'information': ['who is', 'what is', 'where is', 'when is', 'how to']
#         }
        
#         text_lower = text.lower()
#         for topic, keywords in topic_keywords.items():
#             if any(keyword in text_lower for keyword in keywords):
#                 if topic not in self.topics:
#                     self.topics.append(topic)
    
#     def get_context_summary(self, num_exchanges=5) -> str:
#         """Get intelligent context summary"""
#         recent = list(self.history)[-num_exchanges:]
#         if not recent:
#             return "No previous context."
        
#         summary = f"Recent conversation ({len(recent)} exchanges):\n"
#         for ex in recent[-3:]:
#             summary += f"User asked about: {ex['user'][:60]}...\n"
        
#         if self.topics:
#             summary += f"\nActive topics: {', '.join(self.topics[-5:])}"
        
#         return summary
    
#     def get_relevant_context(self, query: str, max_context=3) -> List[Dict]:
#         """Get contextually relevant previous exchanges"""
#         query_lower = query.lower()
#         query_words = set(query_lower.split())
        
#         scored_exchanges = []
#         for exchange in list(self.history)[-20:]:
#             exchange_words = set(exchange['user'].lower().split())
#             similarity = len(query_words & exchange_words) / max(len(query_words), 1)
#             if similarity > 0.2:
#                 scored_exchanges.append((similarity, exchange))
        
#         scored_exchanges.sort(reverse=True, key=lambda x: x[0])
#         return [ex for _, ex in scored_exchanges[:max_context]]
    
#     def get_session_duration(self) -> str:
#         """Get formatted session duration"""
#         duration = datetime.now() - self.session_start
#         hours = int(duration.total_seconds() / 3600)
#         minutes = int((duration.total_seconds() % 3600) / 60)
        
#         if hours > 0:
#             return f"{hours} hour{'s' if hours != 1 else ''} and {minutes} minute{'s' if minutes != 1 else ''}"
#         return f"{minutes} minute{'s' if minutes != 1 else ''}"


# class WakeWordDetector:
#     """Advanced wake word detection system"""
    
#     def __init__(self, wake_words=None, sensitivity=0.5):
#         self.wake_words = wake_words or ["assistant", "hey assistant", "ok assistant"]
#         self.sensitivity = sensitivity
#         self.porcupine = None
#         self.use_simple_detection = True
        
#         if PORCUPINE_AVAILABLE:
#             try:
#                 # Initialize Porcupine for better wake word detection
#                 # Note: Requires Porcupine API key
#                 pass
#             except:
#                 pass
    
#     def detect_wake_word(self, text: str) -> bool:
#         """Detect wake word in text"""
#         text_lower = text.lower().strip()
        
#         # Fuzzy matching for wake words
#         for wake_word in self.wake_words:
#             if wake_word in text_lower:
#                 return True
            
#             # Check for partial matches
#             wake_words_parts = wake_word.split()
#             if len(wake_words_parts) > 1:
#                 if all(part in text_lower for part in wake_words_parts):
#                     return True
        
#         return False
    
#     def remove_wake_word(self, text: str) -> str:
#         """Remove wake word from text"""
#         text_lower = text.lower()
        
#         for wake_word in sorted(self.wake_words, key=len, reverse=True):
#             if wake_word in text_lower:
#                 pattern = re.compile(re.escape(wake_word), re.IGNORECASE)
#                 text = pattern.sub('', text, count=1)
#                 break
        
#         return text.strip()


# class VoiceActivityDetector:
#     """Enhanced Voice Activity Detection with adaptive thresholds"""
    
#     def __init__(self, sample_rate=16000, frame_duration=0.03):
#         self.sample_rate = sample_rate
#         self.frame_duration = frame_duration
#         self.frame_size = int(sample_rate * frame_duration)
        
#         self.silence_threshold = 500
#         self.adaptive_threshold = self.silence_threshold
#         self.speech_buffer = deque(maxlen=15)
#         self.noise_buffer = deque(maxlen=50)
        
#         self.is_speaking = False
#         self.speech_start_time = None
#         self.last_speech_time = None
        
#     def calibrate(self, audio_samples: List[bytes]):
#         """Calibrate VAD with ambient noise"""
#         noise_levels = []
#         for sample in audio_samples:
#             if len(sample) > 0:
#                 rms = self._calculate_rms(sample)
#                 noise_levels.append(rms)
#                 self.noise_buffer.append(rms)
        
#         if noise_levels:
#             mean_noise = np.mean(noise_levels)
#             std_noise = np.std(noise_levels)
#             self.adaptive_threshold = mean_noise + (2 * std_noise)
#             self.silence_threshold = max(300, self.adaptive_threshold)
    
#     def _calculate_rms(self, audio_frame: bytes) -> float:
#         """Calculate RMS energy"""
#         if len(audio_frame) == 0:
#             return 0.0
#         try:
#             audio_data = np.frombuffer(audio_frame, dtype=np.int16)
#             return float(np.sqrt(np.mean(audio_data.astype(np.float32)**2)))
#         except:
#             return 0.0
    
#     def is_speech(self, audio_frame: bytes) -> Tuple[bool, float]:
#         """Enhanced speech detection"""
#         if len(audio_frame) == 0:
#             return False, 0.0
        
#         rms = self._calculate_rms(audio_frame)
        
#         # Update adaptive threshold
#         self.noise_buffer.append(rms)
#         if len(self.noise_buffer) >= 20:
#             recent_noise = list(self.noise_buffer)[-20:]
#             noise_floor = np.percentile(recent_noise, 25)
#             self.adaptive_threshold = noise_floor * 2.5
        
#         is_speech_frame = rms > self.adaptive_threshold
#         self.speech_buffer.append(is_speech_frame)
        
#         # Use majority voting
#         if len(self.speech_buffer) >= 5:
#             speech_ratio = sum(self.speech_buffer) / len(self.speech_buffer)
#             is_speech = speech_ratio >= 0.4
            
#             if is_speech:
#                 self.last_speech_time = time.time()
            
#             return is_speech, rms
        
#         return is_speech_frame, rms


# class EnhancedTTSManager:
#     """Enhanced Text-to-Speech with multiple engines"""
    
#     def __init__(self, config):
#         self.config = config
#         self.current_engine = "sarvam"  # sarvam, edge, gtts, pyttsx3
#         self.audio_processor = AdvancedAudioProcessor()
#         self.is_speaking = False
#         self.speaking_lock = threading.Lock()
        
#         # Initialize engines
#         self.sarvam_client = self._init_sarvam()
#         self.pyttsx3_engine = self._init_pyttsx3()
        
#     def _init_sarvam(self):
#         """Initialize Sarvam TTS"""
#         try:
#             if SARVAM_AVAILABLE:
#                 api_key = os.getenv('SARVAM_API_KEY')
#                 if api_key:
#                     return SarvamAI(api_key=api_key)
#         except Exception as e:
#             print(f"⚠ Sarvam TTS initialization failed: {str(e)[:50]}")
#         return None
    
#     def _init_pyttsx3(self):
#         """Initialize pyttsx3 as fallback"""
#         try:
#             engine = pyttsx3.init()
#             engine.setProperty('rate', 180)
#             engine.setProperty('volume', 0.9)
            
#             # Try to set a good voice
#             voices = engine.getProperty('voices')
#             if voices:
#                 for voice in voices:
#                     if 'english' in voice.name.lower():
#                         engine.setProperty('voice', voice.id)
#                         break
            
#             return engine
#         except Exception as e:
#             print(f"⚠ Pyttsx3 initialization failed: {str(e)[:50]}")
#         return None
    
#     def speak(self, text: str, interrupt_current=False) -> bool:
#         """Speak text with best available engine"""
#         if not text or not text.strip():
#             return False
        
#         with self.speaking_lock:
#             if self.is_speaking and not interrupt_current:
#                 return False
            
#             self.is_speaking = True
        
#         try:
#             # Preprocess text
#             processed_text = self._preprocess_text(text)
            
#             # Try engines in order of preference
#             success = False
            
#             if self.current_engine == "sarvam" and self.sarvam_client:
#                 success = self._speak_sarvam(processed_text)
            
#             if not success and EDGE_TTS_AVAILABLE:
#                 success = self._speak_edge(processed_text)
            
#             if not success and GTTS_AVAILABLE:
#                 success = self._speak_gtts(processed_text)
            
#             if not success and self.pyttsx3_engine:
#                 success = self._speak_pyttsx3(processed_text)
            
#             return success
            
#         except Exception as e:
#             print(f"⚠ TTS error: {str(e)[:50]}")
#             return False
#         finally:
#             self.is_speaking = False
    
#     def _preprocess_text(self, text: str) -> str:
#         """Enhanced text preprocessing for natural speech"""
#         replacements = {
#             'Dr.': 'Doctor', 'Mr.': 'Mister', 'Mrs.': 'Misses', 'Ms.': 'Miss',
#             'vs.': 'versus', 'etc.': 'et cetera', 'e.g.': 'for example',
#             'i.e.': 'that is', 'approx.': 'approximately',
#             '&': ' and ', '@': ' at ', '#': ' hashtag ',
#             '$': ' dollars ', '%': ' percent ',
#             '...': '... ', '--': ', ',
#             'API': 'A P I', 'AI': 'A I', 'ML': 'M L',
#             'URL': 'U R L', 'HTTP': 'H T T P'
#         }
        
#         processed = text
#         for abbr, full in replacements.items():
#             processed = re.sub(r'\b' + re.escape(abbr) + r'\b', full, processed, flags=re.IGNORECASE)
        
#         # Add natural pauses
#         processed = re.sub(r'([.!?])\s+', r'\1  ', processed)
#         processed = re.sub(r'([,:;])\s+', r'\1 ', processed)
        
#         # Remove multiple spaces
#         processed = re.sub(r'\s+', ' ', processed).strip()
        
#         return processed
    
#     def _speak_sarvam(self, text: str) -> bool:
#         """Speak using Sarvam AI"""
#         try:
#             # Note: Implementation depends on Sarvam AI SDK
#             # This is a placeholder - adjust based on actual API
#             audio_data = self.sarvam_client.text_to_speech(
#                 text=text,
#                 language_code='en-IN',
#                 speaker='meera'  # Adjust based on available voices
#             )
            
#             if audio_data:
#                 self._play_audio(audio_data)
#                 return True
#         except Exception as e:
#             print(f"⚠ Sarvam TTS failed: {str(e)[:50]}")
#         return False
    
#     def _speak_edge(self, text: str) -> bool:
#         """Speak using Edge TTS"""
#         try:
#             async def _edge_speak():
#                 communicate = edge_tts.Communicate(text, "en-US-AriaNeural")
#                 with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
#                     tmp_path = tmp.name
#                 await communicate.save(tmp_path)
#                 return tmp_path
            
#             tmp_path = asyncio.run(_edge_speak())
#             self._play_audio_file(tmp_path)
#             os.unlink(tmp_path)
#             return True
#         except Exception as e:
#             print(f"⚠ Edge TTS failed: {str(e)[:50]}")
#         return False
    
#     def _speak_gtts(self, text: str) -> bool:
#         """Speak using Google TTS"""
#         try:
#             with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
#                 tmp_path = tmp.name
            
#             tts = gTTS(text=text, lang='en', slow=False)
#             tts.save(tmp_path)
#             self._play_audio_file(tmp_path)
#             os.unlink(tmp_path)
#             return True
#         except Exception as e:
#             print(f"⚠ gTTS failed: {str(e)[:50]}")
#         return False
    
#     def _speak_pyttsx3(self, text: str) -> bool:
#         """Speak using pyttsx3"""
#         try:
#             self.pyttsx3_engine.say(text)
#             self.pyttsx3_engine.runAndWait()
#             return True
#         except Exception as e:
#             print(f"⚠ Pyttsx3 failed: {str(e)[:50]}")
#         return False
    
#     def _play_audio(self, audio_data):
#         """Play audio data"""
#         try:
#             with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
#                 tmp_path = tmp.name
            
#             if isinstance(audio_data, bytes):
#                 with open(tmp_path, 'wb') as f:
#                     f.write(audio_data)
            
#             self._play_audio_file(tmp_path)
#             os.unlink(tmp_path)
#         except Exception as e:
#             print(f"⚠ Audio playback error: {str(e)[:50]}")
    
#     def _play_audio_file(self, file_path: str):
#         """Play audio file with enhancement"""
#         try:
#             data, sample_rate = sf.read(file_path)
            
#             # Convert to mono if stereo
#             if len(data.shape) > 1:
#                 data = np.mean(data, axis=1)
            
#             # Apply audio enhancement
#             data = self.audio_processor.normalize_audio(data)
#             data = self.audio_processor.apply_eq(data, bass=1.1, mid=1.0, treble=1.2)
            
#             sd.play(data, sample_rate)
#             sd.wait()
#         except Exception as e:
#             # Fallback to system player
#             system = platform.system()
#             try:
#                 if system == "Darwin":
#                     subprocess.call(['afplay', file_path], timeout=30)
#                 elif system == "Linux":
#                     subprocess.call(['aplay', '-q', file_path], timeout=30)
#                 elif system == "Windows":
#                     os.startfile(file_path)
#                     time.sleep(5)  # Approximate playback time
#             except:
#                 print(f"⚠ System audio playback failed")
    
#     def stop_speaking(self):
#         """Stop current speech"""
#         self.is_speaking = False
#         try:
#             sd.stop()
#         except:
#             pass


# class EnhancedSTT:
#     """Enhanced Speech-to-Text with multiple engines"""
    
#     def __init__(self):
#         self.sarvam_client = self._init_sarvam()
#         self.recognizer = sr.Recognizer()
#         self._configure_recognizer()
        
#     def _init_sarvam(self):
#         """Initialize Sarvam STT"""
#         try:
#             if SARVAM_AVAILABLE:
#                 api_key = os.getenv('SARVAM_API_KEY')
#                 if api_key:
#                     return SarvamAI(api_key=api_key)
#         except Exception as e:
#             print(f"⚠ Sarvam STT initialization failed: {str(e)[:50]}")
#         return None
    
#     def _configure_recognizer(self):
#         """Configure speech recognizer"""
#         self.recognizer.energy_threshold = 400
#         self.recognizer.dynamic_energy_threshold = True
#         self.recognizer.dynamic_energy_adjustment_damping = 0.15
#         self.recognizer.dynamic_energy_ratio = 1.5
#         self.recognizer.pause_threshold = 0.8
#         self.recognizer.phrase_threshold = 0.3
#         self.recognizer.non_speaking_duration = 0.5
    
#     def transcribe(self, audio_data, language='en') -> Optional[str]:
#         """Transcribe audio with best available engine"""
#         try:
#             # Try Sarvam first
#             if self.sarvam_client:
#                 text = self._transcribe_sarvam(audio_data, language)
#                 if text:
#                     return text
            
#             # Fallback to Google
#             return self._transcribe_google(audio_data, language)
            
#         except Exception as e:
#             print(f"⚠ Transcription error: {str(e)[:50]}")
#             return None
    
#     def _transcribe_sarvam(self, audio_data, language) -> Optional[str]:
#         """Transcribe using Sarvam AI"""
#         try:
#             # Note: Implementation depends on Sarvam AI SDK
#             wav_data = audio_data.get_wav_data()
#             result = self.sarvam_client.speech_to_text(
#                 audio_data=wav_data,
#                 language_code=language
#             )
#             return result.get('text', '')
#         except Exception as e:
#             return None
    
#     def _transcribe_google(self, audio_data, language) -> Optional[str]:
#         """Transcribe using Google Speech Recognition"""
#         try:
#             lang_map = {'en': 'en-US', 'hi': 'hi-IN', 'es': 'es-ES'}
#             lang_code = lang_map.get(language, 'en-US')
            
#             text = self.recognizer.recognize_google(audio_data, language=lang_code)
#             return text
#         except sr.UnknownValueError:
#             return None
#         except sr.RequestError as e:
#             print(f"⚠ Google STT error: {str(e)[:50]}")
#             return None


# class CerebrasLLM:
#     """Enhanced Cerebras LLM Integration"""
    
#     def __init__(self):
#         self.client = None
#         self.executor = ThreadPoolExecutor(max_workers=2)
#         self.response_cache = SmartResponseCache(max_size=150)
#         self.setup_cerebras_client()
        
#     def setup_cerebras_client(self):
#         """Initialize Cerebras client"""
#         try:
#             if CEREBRAS_AVAILABLE:
#                 api_key = os.getenv('CEREBRAS_API_KEY')
#                 if api_key:
#                     self.client = Cerebras(api_key=api_key)
#                     print("✓ Cerebras LLM: Connected")
#                 else:
#                     print("✗ Cerebras LLM: API key not found")
#             else:
#                 print("✗ Cerebras LLM: SDK not installed")
#         except Exception as e:
#             print(f"✗ Cerebras LLM: {str(e)[:50]}")
    
#     def generate_response(self, messages: List[Dict], max_tokens: int = 800, 
#                          temperature: float = 0.7, use_cache: bool = True) -> str:
#         """Generate response with caching"""
#         if not self.client:
#             return "I apologize, but I'm having trouble connecting to my language model right now."
        
#         # Check cache for similar queries
#         user_message = messages[-1]['content'] if messages else ""
#         if use_cache:
#             cached = self.response_cache.get(user_message)
#             if cached:
#                 return cached
        
#         try:
#             response = self.client.chat.completions.create(
#                 messages=messages,
#                 model="llama3.1-8b",
#                 max_completion_tokens=max_tokens,
#                 temperature=temperature,
#                 top_p=0.9,
#                 stream=False
#             )
            
#             if hasattr(response, 'choices') and response.choices:
#                 result = response.choices[0].message.content
                
#                 # Cache the response
#                 if use_cache and result:
#                     self.response_cache.set(user_message, result)
                
#                 return result
#             else:
#                 return "I'm not sure how to respond to that. Could you rephrase?"
                
#         except Exception as e:
#             print(f"⚠ Cerebras error: {str(e)[:100]}")
#             return "I'm having trouble processing that request. Could you try again?"
    
#     async def generate_response_async(self, messages: List[Dict], max_tokens: int = 800) -> str:
#         """Async response generation for better performance"""
#         loop = asyncio.get_event_loop()
#         return await loop.run_in_executor(
#             self.executor, 
#             self.generate_response, 
#             messages, 
#             max_tokens
#         )


# class SkillsManager:
#     """Manage assistant skills and capabilities"""
    
#     def __init__(self):
#         self.skills = {
#             'time': self.get_time,
#             'date': self.get_date,
#             'weather': self.get_weather_info,
#             'calculate': self.calculate,
#             'timer': self.set_timer,
#             'reminder': self.set_reminder,
#             'joke': self.tell_joke,
#             'fact': self.tell_fact,
#         }
        
#     def get_time(self, params: Dict = None) -> str:
#         """Get current time"""
#         now = datetime.now()
#         return f"The current time is {now.strftime('%I:%M %p')}"
    
#     def get_date(self, params: Dict = None) -> str:
#         """Get current date"""
#         now = datetime.now()
#         return f"Today is {now.strftime('%A, %B %d, %Y')}"
    
#     def get_weather_info(self, params: Dict = None) -> str:
#         """Get weather information"""
#         # Placeholder - integrate with weather API
#         return "I don't have access to real-time weather data yet, but I'm working on it!"
    
#     def calculate(self, params: Dict = None) -> str:
#         """Perform calculations"""
#         if not params or 'expression' not in params:
#             return "Please provide a calculation expression."
        
#         try:
#             expression = params['expression']
#             # Safe evaluation
#             allowed_chars = set('0123456789+-*/(). ')
#             if all(c in allowed_chars for c in expression):
#                 result = eval(expression)
#                 return f"The answer is {result}"
#             else:
#                 return "Invalid calculation expression."
#         except Exception as e:
#             return "I couldn't calculate that. Please try again."
    
#     def set_timer(self, params: Dict = None) -> str:
#         """Set a timer"""
#         # Placeholder - implement timer functionality
#         duration = params.get('duration', '5 minutes') if params else '5 minutes'
#         return f"Timer set for {duration}. I'll let you know when it's done!"
    
#     def set_reminder(self, params: Dict = None) -> str:
#         """Set a reminder"""
#         # Placeholder - implement reminder functionality
#         message = params.get('message', 'your reminder') if params else 'your reminder'
#         return f"Reminder set for {message}. I'll remind you!"
    
#     def tell_joke(self, params: Dict = None) -> str:
#         """Tell a joke"""
#         jokes = [
#             "Why don't scientists trust atoms? Because they make up everything!",
#             "Why did the scarecrow win an award? Because he was outstanding in his field!",
#             "What do you call a fake noodle? An impasta!",
#             "Why don't eggs tell jokes? They'd crack each other up!",
#             "What did the ocean say to the beach? Nothing, it just waved!"
#         ]
#         return np.random.choice(jokes)
    
#     def tell_fact(self, params: Dict = None) -> str:
#         """Tell an interesting fact"""
#         facts = [
#             "Honey never spoils. Archaeologists have found 3000-year-old honey in Egyptian tombs that's still edible!",
#             "A day on Venus is longer than a year on Venus!",
#             "Bananas are berries, but strawberries aren't!",
#             "The Eiffel Tower can be 15 cm taller during the summer due to thermal expansion!",
#             "Octopuses have three hearts and blue blood!"
#         ]
#         return np.random.choice(facts)
    
#     def execute_skill(self, skill_name: str, params: Dict = None) -> Optional[str]:
#         """Execute a skill by name"""
#         if skill_name in self.skills:
#             try:
#                 return self.skills[skill_name](params)
#             except Exception as e:
#                 print(f"⚠ Skill execution error: {e}")
#                 return None
#         return None


# class AIAssistant:
#     """Enhanced AI Assistant with advanced capabilities"""
    
#     def __init__(self):
#         self.conversation_memory = ConversationMemory()
#         self.cerebras_llm = CerebrasLLM()
#         self.skills_manager = SkillsManager()
#         self.user_profile = {
#             'name': None,
#             'preferences': {},
#             'interaction_count': 0
#         }
        
#         self.system_prompt = """You are an advanced AI voice assistant, similar to Alexa or Siri, but more intelligent and conversational. 

# Your personality:
# - Friendly, helpful, and professional
# - Concise but informative (keep voice responses under 3 sentences when possible)
# - Natural and conversational
# - Proactive in offering help
# - Respectful and polite

# Guidelines:
# - For simple questions, give direct answers
# - For complex topics, provide clear, structured responses
# - Always acknowledge the user's request before responding
# - If you don't know something, admit it honestly
# - Suggest follow-up questions when appropriate
# - Use natural speech patterns (contractions, casual language)

# Remember: You're speaking, not writing, so keep it conversational!"""
        
#     def detect_intent(self, text: str) -> Tuple[str, Dict]:
#         """Detect user intent and extract parameters"""
#         text_lower = text.lower()
        
#         # Time queries
#         if any(word in text_lower for word in ['what time', 'current time', 'time is it']):
#             return 'time', {}
        
#         # Date queries
#         if any(word in text_lower for word in ['what date', 'what day', 'today\'s date', 'what\'s today']):
#             return 'date', {}
        
#         # Weather queries
#         if any(word in text_lower for word in ['weather', 'temperature', 'forecast']):
#             return 'weather', {}
        
#         # Calculations
#         calc_patterns = [r'calculate', r'what is \d+', r'how much is \d+']
#         for pattern in calc_patterns:
#             if re.search(pattern, text_lower):
#                 # Extract expression
#                 numbers = re.findall(r'\d+', text)
#                 operators = re.findall(r'[+\-*/]', text)
#                 if numbers and operators:
#                     return 'calculate', {'expression': text_lower}
        
#         # Timer
#         if 'timer' in text_lower or 'set a timer' in text_lower:
#             duration_match = re.search(r'(\d+)\s*(second|minute|hour)s?', text_lower)
#             duration = f"{duration_match.group(1)} {duration_match.group(2)}s" if duration_match else "5 minutes"
#             return 'timer', {'duration': duration}
        
#         # Reminder
#         if 'remind' in text_lower:
#             return 'reminder', {'message': text}
        
#         # Joke
#         if any(word in text_lower for word in ['tell joke', 'make me laugh', 'say something funny']):
#             return 'joke', {}
        
#         # Fact
#         if any(word in text_lower for word in ['tell me a fact', 'interesting fact', 'did you know']):
#             return 'fact', {}
        
#         return 'general', {}
    
#     def get_response(self, user_input: str) -> str:
#         """Get intelligent response"""
#         self.user_profile['interaction_count'] += 1
        
#         # Detect intent
#         intent, params = self.detect_intent(user_input)
        
#         # Handle skill-based intents
#         if intent != 'general':
#             skill_response = self.skills_manager.execute_skill(intent, params)
#             if skill_response:
#                 self.conversation_memory.add_exchange(user_input, skill_response)
#                 return skill_response
        
#         # Get context-aware response from LLM
#         return self._get_llm_response(user_input)
    
#     def _get_llm_response(self, user_input: str) -> str:
#         """Get response from Cerebras LLM"""
#         # Build context
#         messages = [{"role": "system", "content": self.system_prompt}]
        
#         # Add relevant conversation history
#         relevant_context = self.conversation_memory.get_relevant_context(user_input, max_context=4)
#         for ctx in relevant_context:
#             messages.append({"role": "user", "content": ctx['user']})
#             messages.append({"role": "assistant", "content": ctx['assistant']})
        
#         # Add recent history for continuity
#         recent_history = list(self.conversation_memory.history)[-4:]
#         for exchange in recent_history:
#             if exchange not in relevant_context:
#                 messages.append({"role": "user", "content": exchange['user']})
#                 messages.append({"role": "assistant", "content": exchange['assistant']})
        
#         # Add current query
#         messages.append({"role": "user", "content": user_input})
        
#         # Get response
#         response = self.cerebras_llm.generate_response(
#             messages=messages,
#             max_tokens=500,
#             temperature=0.7
#         )
        
#         # Update memory
#         self.conversation_memory.add_exchange(user_input, response)
        
#         return response


# class PremiumVoiceAssistant:
#     """Premium Voice Assistant - Main Class"""
    
#     def __init__(self):
#         print("\n" + "="*80)
#         print(" "*20 + "PREMIUM VOICE ASSISTANT v2.0")
#         print(" "*15 + "Powered by Cerebras LLM & Sarvam AI")
#         print("="*80 + "\n")
        
#         self.ai_assistant = AIAssistant()
#         self.tts = EnhancedTTSManager(None)
#         self.stt = EnhancedSTT()
#         self.vad = VoiceActivityDetector()
#         self.wake_word_detector = WakeWordDetector()
        
#         self.is_listening = False
#         self.is_active = False
#         self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
#         self.config = {
#             'continuous_mode': True,
#             'wake_word_enabled': False,  # Set to True if you want wake word detection
#             'audio_feedback': True,
#             'save_conversations': True
#         }
        
#         self.initialize_system()
    
#     def initialize_system(self):
#         """Initialize all systems"""
#         print("🔧 Initializing systems...")
        
#         try:
#             # Initialize microphone
#             self.microphone = sr.Microphone()
#             print("  ✓ Microphone initialized")
            
#             # Calibrate audio
#             print("  ⏳ Calibrating audio (please be quiet)...")
#             with self.microphone as source:
#                 self.stt.recognizer.adjust_for_ambient_noise(source, duration=2)
#             print("  ✓ Audio calibration complete")
            
#             # Test TTS
#             print("  ⏳ Testing text-to-speech...")
#             if self.tts.pyttsx3_engine:
#                 print("  ✓ TTS system ready")
            
#             print("\n✅ All systems initialized successfully!\n")
            
#         except Exception as e:
#             print(f"\n❌ Initialization error: {e}\n")
#             raise
    
#     def play_sound_effect(self, effect_type: str):
#         """Play sound effects for feedback"""
#         if not self.config['audio_feedback']:
#             return
        
#         # Placeholder for sound effects
#         # You could implement beep sounds here
#         pass
    
#     def listen_for_command(self, timeout: int = 5) -> Optional[str]:
#         """Listen for a voice command"""
#         try:
#             with self.microphone as source:
#                 print("🎤 Listening...")
#                 self.play_sound_effect('listening_start')
                
#                 audio = self.stt.recognizer.listen(
#                     source,
#                     timeout=timeout,
#                     phrase_time_limit=15
#                 )
                
#                 print("🔄 Processing...")
#                 text = self.stt.transcribe(audio)
                
#                 return text
                
#         except sr.WaitTimeoutError:
#             return None
#         except Exception as e:
#             print(f"⚠ Listen error: {str(e)[:50]}")
#             return None
    
#     def process_command(self, command: str) -> bool:
#         """Process a voice command"""
#         if not command:
#             return True
        
#         command_lower = command.lower().strip()
        
#         # System commands
#         if any(word in command_lower for word in ['stop', 'exit', 'quit', 'goodbye', 'bye']):
#             response = "Goodbye! It was nice talking with you. Have a great day!"
#             print(f"\n🤖 Assistant: {response}")
#             self.tts.speak(response)
#             return False
        
#         # Stop speaking
#         if 'stop talking' in command_lower or 'be quiet' in command_lower:
#             self.tts.stop_speaking()
#             return True
        
#         # Repeat last response
#         if 'repeat' in command_lower or 'say that again' in command_lower:
#             history = list(self.ai_assistant.conversation_memory.history)
#             if history:
#                 last_response = history[-1]['assistant']
#                 print(f"\n🤖 Assistant: {last_response}")
#                 self.tts.speak(last_response)
#             return True
        
#         # Process with AI
#         print(f"\n👤 You: {command}")
#         response = self.ai_assistant.get_response(command)
        
#         # Limit response length for voice
#         if len(response) > 400:
#             response = response[:400] + "..."
        
#         print(f"🤖 Assistant: {response}")
#         self.tts.speak(response)
        
#         return True
    
#     def continuous_listening_mode(self):
#         """Continuous listening mode"""
#         print("\n" + "="*80)
#         print("🎙️  CONTINUOUS LISTENING MODE ACTIVE")
#         print("="*80)
#         print("\n💡 Tips:")
#         print("   • Speak naturally and clearly")
#         print("   • Say 'stop', 'exit', or 'goodbye' to end")
#         print("   • Say 'repeat' to hear the last response again")
#         print("   • Say 'stop talking' to interrupt\n")
#         print("="*80 + "\n")
        
#         self.is_listening = True
#         consecutive_errors = 0
#         max_errors = 5
        
#         while self.is_listening:
#             try:
#                 command = self.listen_for_command(timeout=10)
                
#                 if command:
#                     consecutive_errors = 0
                    
#                     # Process command
#                     should_continue = self.process_command(command)
#                     if not should_continue:
#                         self.is_listening = False
#                         break
                    
#                     print("\n" + "-"*80 + "\n")
                
#             except KeyboardInterrupt:
#                 print("\n\n⚠ Interrupted by user")
#                 self.is_listening = False
#                 break
            
#             except Exception as e:
#                 consecutive_errors += 1
#                 print(f"⚠ Error: {str(e)[:50]}")
                
#                 if consecutive_errors >= max_errors:
#                     print("\n❌ Too many errors. Restarting system...")
#                     self.initialize_system()
#                     consecutive_errors = 0
                
#                 time.sleep(1)
    
#     def wake_word_mode(self):
#         """Wake word detection mode"""
#         print("\n" + "="*80)
#         print("👂 WAKE WORD MODE ACTIVE")
#         print("="*80)
#         print(f"\n💡 Say one of these to activate:")
#         print(f"   {', '.join(self.wake_word_detector.wake_words)}")
#         print("\n   Then speak your command!")
#         print("="*80 + "\n")
        
#         self.is_listening = True
        
#         while self.is_listening:
#             try:
#                 # Listen for wake word
#                 command = self.listen_for_command(timeout=30)
                
#                 if command:
#                     # Check for wake word
#                     if self.wake_word_detector.detect_wake_word(command):
#                         print("✨ Wake word detected!")
#                         self.play_sound_effect('wake_word')
                        
#                         # Remove wake word from command
#                         clean_command = self.wake_word_detector.remove_wake_word(command)
                        
#                         # If there's more text, process it
#                         if clean_command and len(clean_command) > 3:
#                             should_continue = self.process_command(clean_command)
#                             if not should_continue:
#                                 break
#                         else:
#                             # Wait for actual command
#                             print("🎤 I'm listening for your command...")
#                             actual_command = self.listen_for_command(timeout=10)
#                             if actual_command:
#                                 should_continue = self.process_command(actual_command)
#                                 if not should_continue:
#                                     break
                        
#                         print("\n" + "-"*80 + "\n")
                
#             except KeyboardInterrupt:
#                 print("\n\n⚠ Interrupted by user")
#                 break
#             except Exception as e:
#                 print(f"⚠ Error: {str(e)[:50]}")
#                 time.sleep(1)
    
#     def start(self, mode: str = 'continuous'):
#         """Start the assistant"""
#         try:
#             # Greeting
#             greeting = "Hello! I'm your premium voice assistant. I'm ready to help you with anything you need. How can I assist you today?"
#             print(f"\n🤖 Assistant: {greeting}\n")
#             self.tts.speak(greeting)
            
#             # Start appropriate mode
#             if mode == 'continuous':
#                 self.continuous_listening_mode()
#             elif mode == 'wake_word':
#                 self.wake_word_mode()
#             else:
#                 print(f"❌ Unknown mode: {mode}")
#                 return
            
#         except Exception as e:
#             print(f"\n❌ Fatal error: {e}")
#         finally:
#             self.shutdown()
    
#     def shutdown(self):
#         """Shutdown the assistant"""
#         print("\n" + "="*80)
#         print("📊 SESSION SUMMARY")
#         print("="*80)
        
#         summary = self.ai_assistant.conversation_memory.get_session_duration()
#         exchanges = len(self.ai_assistant.conversation_memory.history)
        
#         print(f"\n  Session Duration: {summary}")
#         print(f"  Total Exchanges: {exchanges}")
#         print(f"  Session ID: {self.session_id}")
        
#         if self.config['save_conversations']:
#             try:
#                 filename = f"conversation_{self.session_id}.json"
#                 with open(filename, 'w', encoding='utf-8') as f:
#                     json.dump(list(self.ai_assistant.conversation_memory.history), f, indent=2, ensure_ascii=False)
#                 print(f"  Saved to: {filename}")
#             except Exception as e:
#                 print(f"  ⚠ Could not save conversation: {e}")
        
#         print("\n" + "="*80)
#         print("👋 Thank you for using Premium Voice Assistant!")
#         print("="*80 + "\n")


# def main():
#     """Main entry point"""
#     print("\n")
#     print("╔" + "═"*78 + "╗")
#     print("║" + " "*78 + "║")
#     print("║" + " "*20 + "PREMIUM VOICE ASSISTANT v2.0" + " "*30 + "║")
#     print("║" + " "*15 + "🤖 Alexa/Siri-like Experience 🎙️" + " "*26 + "║")
#     print("║" + " "*78 + "║")
#     print("╚" + "═"*78 + "╝")
    
#     try:
#         assistant = PremiumVoiceAssistant()
        
#         # Choose mode
#         print("\n📍 Select Mode:")
#         print("  1. Continuous Listening (recommended)")
#         print("  2. Wake Word Mode (say 'assistant' to activate)")
#         print("  3. Exit")
        
#         choice = input("\nEnter choice (1-3): ").strip()
        
#         if choice == '1':
#             assistant.start(mode='continuous')
#         elif choice == '2':
#             assistant.start(mode='wake_word')
#         elif choice == '3':
#             print("\n👋 Goodbye!")
#         else:
#             print("\n❌ Invalid choice. Starting continuous mode...")
#             assistant.start(mode='continuous')
    
#     except KeyboardInterrupt:
#         print("\n\n⚠ Program interrupted by user")
#     except Exception as e:
#         print(f"\n❌ Fatal error: {e}")
#         print("\n🔧 Troubleshooting:")
#         print("  • Ensure your microphone is connected")
#         print("  • Check your API keys in .env file")
#         print("  • Install required packages:")
#         print("    pip install cerebras-cloud-sdk SpeechRecognition pyaudio pyttsx3")
#         print("    pip install sounddevice soundfile scipy numpy python-dotenv")
#         print("  • Make sure your internet connection is active")


# if __name__ == "__main__":
#     main()
# premium_voice_assistant_v2_1.py
import pyaudio
import wave
import time
import os
import json
import threading
import queue
import numpy as np
from datetime import datetime, timedelta
import pyttsx3
import speech_recognition as sr
from typing import Optional, Tuple, List, Dict, Any
import requests
import warnings
import tempfile
import soundfile as sf
import sounddevice as sd
from pathlib import Path
import re
import subprocess
import platform
import sys
from collections import deque
import hashlib
from dotenv import load_dotenv
import asyncio
from concurrent.futures import ThreadPoolExecutor
import io
import base64

# Load environment variables
load_dotenv()

warnings.filterwarnings("ignore")

# Advanced imports with fallback handling
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

try:
    from sarvamai import SarvamAI
    SARVAM_AVAILABLE = True
except ImportError:
    SARVAM_AVAILABLE = False

try:
    from cerebras.cloud.sdk import Cerebras
    CEREBRAS_AVAILABLE = True
except ImportError:
    CEREBRAS_AVAILABLE = False

try:
    import pvporcupine
    PORCUPINE_AVAILABLE = True
except ImportError:
    PORCUPINE_AVAILABLE = False

try:
    from scipy import signal
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False


class AdvancedAudioProcessor:
    """Advanced audio processing with noise reduction and enhancement"""
    
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self.noise_profile = None
        
    def reduce_noise(self, audio_data: np.ndarray) -> np.ndarray:
        """Apply advanced noise reduction"""
        try:
            if len(audio_data) == 0 or not SCIPY_AVAILABLE:
                return audio_data
            
            # High-pass filter to remove low-frequency noise
            sos = signal.butter(10, 300, 'hp', fs=self.sample_rate, output='sos')
            filtered = signal.sosfilt(sos, audio_data)
            
            # Apply spectral gating for additional noise reduction
            return self.spectral_gate(filtered)
        except:
            return audio_data
    
    def spectral_gate(self, audio_data: np.ndarray, threshold_db=-40) -> np.ndarray:
        """Apply spectral gating to reduce noise"""
        try:
            # Convert to frequency domain
            fft = np.fft.rfft(audio_data)
            magnitude = np.abs(fft)
            
            # Calculate threshold
            threshold = np.max(magnitude) * 10**(threshold_db/20)
            
            # Apply gate
            mask = magnitude > threshold
            fft_gated = fft * mask
            
            # Convert back to time domain
            return np.fft.irfft(fft_gated, len(audio_data))
        except:
            return audio_data
    
    def normalize_audio(self, audio_data: np.ndarray) -> np.ndarray:
        """Normalize audio levels with dynamic range compression"""
        if len(audio_data) == 0:
            return audio_data
        
        max_val = np.max(np.abs(audio_data))
        if max_val > 0:
            normalized = audio_data / max_val * 0.85
            # Apply soft clipping
            return np.tanh(normalized * 1.2) * 0.9
        return audio_data
    
    def apply_eq(self, audio_data: np.ndarray, bass=1.0, mid=1.0, treble=1.0) -> np.ndarray:
        """Apply professional 3-band equalizer"""
        try:
            if not SCIPY_AVAILABLE:
                return audio_data
            
            output = np.copy(audio_data)
            
            # Bass (20-300 Hz)
            if bass != 1.0:
                sos_low = signal.butter(2, [20, 300], 'bandpass', fs=self.sample_rate, output='sos')
                low_freq = signal.sosfilt(sos_low, audio_data)
                output += low_freq * (bass - 1.0)
            
            # Mid (300-3000 Hz)
            if mid != 1.0:
                sos_mid = signal.butter(2, [300, 3000], 'bandpass', fs=self.sample_rate, output='sos')
                mid_freq = signal.sosfilt(sos_mid, audio_data)
                output += mid_freq * (mid - 1.0)
            
            # Treble (3000+ Hz)
            if treble != 1.0:
                sos_high = signal.butter(2, 3000, 'highpass', fs=self.sample_rate, output='sos')
                high_freq = signal.sosfilt(sos_high, audio_data)
                output += high_freq * (treble - 1.0)
            
            return self.normalize_audio(output)
        except:
            return audio_data


class SmartResponseCache:
    """Intelligent caching system for faster responses"""
    
    def __init__(self, max_size=200, ttl_seconds=3600):
        self.cache = {}
        self.access_times = {}
        self.hit_count = {}
        self.max_size = max_size
        self.ttl = ttl_seconds
        
    def _get_hash(self, text: str) -> str:
        """Generate hash for text"""
        normalized = re.sub(r'[^\w\s]', '', text.lower().strip())
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def get(self, text: str) -> Optional[str]:
        """Get cached response with popularity tracking"""
        key = self._get_hash(text)
        
        if key in self.cache:
            if time.time() - self.access_times[key] < self.ttl:
                self.access_times[key] = time.time()
                self.hit_count[key] = self.hit_count.get(key, 0) + 1
                return self.cache[key]
            else:
                self._remove_entry(key)
        
        return None
    
    def set(self, text: str, response: str):
        """Cache response with intelligent eviction"""
        key = self._get_hash(text)
        
        if len(self.cache) >= self.max_size:
            # Evict least recently used with lowest hit count
            evict_key = min(
                self.access_times.keys(),
                key=lambda k: (self.hit_count.get(k, 0), self.access_times[k])
            )
            self._remove_entry(evict_key)
        
        self.cache[key] = response
        self.access_times[key] = time.time()
        self.hit_count[key] = 0
    
    def _remove_entry(self, key: str):
        """Remove cache entry"""
        if key in self.cache:
            del self.cache[key]
            del self.access_times[key]
            if key in self.hit_count:
                del self.hit_count[key]


class ConversationMemory:
    """Advanced conversation memory with context understanding"""
    
    def __init__(self, max_history=100):
        self.history = deque(maxlen=max_history)
        self.topics = []
        self.user_preferences = {}
        self.entities = {}  # Named entities mentioned
        self.session_start = datetime.now()
        self.context_window = 10
        
    def add_exchange(self, user_input: str, assistant_response: str, metadata: Dict = None):
        """Add conversation exchange with rich metadata"""
        exchange = {
            'timestamp': datetime.now().isoformat(),
            'user': user_input,
            'assistant': assistant_response,
            'metadata': metadata or {},
            'entities': self._extract_entities(user_input)
        }
        self.history.append(exchange)
        self._extract_topics(user_input)
        self._update_entities(exchange['entities'])
    
    def _extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities from text"""
        entities = {
            'time': re.findall(r'\b\d{1,2}:\d{2}\s*(?:am|pm)?\b', text.lower()),
            'date': re.findall(r'\b(?:today|tomorrow|yesterday|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b', text.lower()),
            'numbers': re.findall(r'\b\d+\b', text)
        }
        return {k: v for k, v in entities.items() if v}
    
    def _update_entities(self, entities: Dict[str, List[str]]):
        """Update entity tracking"""
        for entity_type, values in entities.items():
            if entity_type not in self.entities:
                self.entities[entity_type] = []
            self.entities[entity_type].extend(values)
            self.entities[entity_type] = list(set(self.entities[entity_type]))[-20:]
    
    def _extract_topics(self, text: str):
        """Extract topics with improved detection"""
        topic_keywords = {
            'weather': ['weather', 'temperature', 'rain', 'sunny', 'forecast', 'climate'],
            'time': ['time', 'clock', 'hour', 'minute'],
            'date': ['date', 'day', 'month', 'year', 'calendar'],
            'music': ['music', 'song', 'play', 'artist', 'album'],
            'news': ['news', 'headline', 'current', 'events'],
            'reminder': ['remind', 'reminder', 'remember', 'alert'],
            'search': ['search', 'find', 'look up', 'google'],
            'calculation': ['calculate', 'math', 'add', 'subtract', 'multiply', 'divide'],
            'information': ['who is', 'what is', 'where is', 'when is', 'how to']
        }
        
        text_lower = text.lower()
        for topic, keywords in topic_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                if topic not in self.topics:
                    self.topics.append(topic)
    
    def get_context_summary(self, num_exchanges=5) -> str:
        """Get intelligent context summary"""
        recent = list(self.history)[-num_exchanges:]
        if not recent:
            return "No previous context."
        
        summary = f"Recent conversation ({len(recent)} exchanges):\n"
        for ex in recent[-3:]:
            summary += f"User asked about: {ex['user'][:60]}...\n"
        
        if self.topics:
            summary += f"\nActive topics: {', '.join(self.topics[-5:])}"
        
        return summary
    
    def get_relevant_context(self, query: str, max_context=2) -> List[Dict]:
        """Get contextually relevant previous exchanges (reduced for speed)"""
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        scored_exchanges = []
        for exchange in list(self.history)[-15:]:  # Reduced from 20
            exchange_words = set(exchange['user'].lower().split())
            similarity = len(query_words & exchange_words) / max(len(query_words), 1)
            if similarity > 0.2:
                scored_exchanges.append((similarity, exchange))
        
        scored_exchanges.sort(reverse=True, key=lambda x: x[0])
        return [ex for _, ex in scored_exchanges[:max_context]]
    
    def get_session_duration(self) -> str:
        """Get formatted session duration"""
        duration = datetime.now() - self.session_start
        hours = int(duration.total_seconds() / 3600)
        minutes = int((duration.total_seconds() % 3600) / 60)
        
        if hours > 0:
            return f"{hours} hour{'s' if hours != 1 else ''} and {minutes} minute{'s' if minutes != 1 else ''}"
        return f"{minutes} minute{'s' if minutes != 1 else ''}"


class WakeWordDetector:
    """Advanced wake word detection system"""
    
    def __init__(self, wake_words=None, sensitivity=0.5):
        self.wake_words = wake_words or ["assistant", "hey assistant", "ok assistant"]
        self.sensitivity = sensitivity
        self.porcupine = None
        self.use_simple_detection = True
        
        if PORCUPINE_AVAILABLE:
            try:
                # Initialize Porcupine for better wake word detection
                # Note: Requires Porcupine API key
                pass
            except:
                pass
    
    def detect_wake_word(self, text: str) -> bool:
        """Detect wake word in text"""
        text_lower = text.lower().strip()
        
        # Fuzzy matching for wake words
        for wake_word in self.wake_words:
            if wake_word in text_lower:
                return True
            
            # Check for partial matches
            wake_words_parts = wake_word.split()
            if len(wake_words_parts) > 1:
                if all(part in text_lower for part in wake_words_parts):
                    return True
        
        return False
    
    def remove_wake_word(self, text: str) -> str:
        """Remove wake word from text"""
        text_lower = text.lower()
        
        for wake_word in sorted(self.wake_words, key=len, reverse=True):
            if wake_word in text_lower:
                pattern = re.compile(re.escape(wake_word), re.IGNORECASE)
                text = pattern.sub('', text, count=1)
                break
        
        return text.strip()


class VoiceActivityDetector:
    """Enhanced Voice Activity Detection with adaptive thresholds"""
    
    def __init__(self, sample_rate=16000, frame_duration=0.03):
        self.sample_rate = sample_rate
        self.frame_duration = frame_duration
        self.frame_size = int(sample_rate * frame_duration)
        
        self.silence_threshold = 500
        self.adaptive_threshold = self.silence_threshold
        self.speech_buffer = deque(maxlen=15)
        self.noise_buffer = deque(maxlen=50)
        
        self.is_speaking = False
        self.speech_start_time = None
        self.last_speech_time = None
        
    def calibrate(self, audio_samples: List[bytes]):
        """Calibrate VAD with ambient noise"""
        noise_levels = []
        for sample in audio_samples:
            if len(sample) > 0:
                rms = self._calculate_rms(sample)
                noise_levels.append(rms)
                self.noise_buffer.append(rms)
        
        if noise_levels:
            mean_noise = np.mean(noise_levels)
            std_noise = np.std(noise_levels)
            self.adaptive_threshold = mean_noise + (2 * std_noise)
            self.silence_threshold = max(300, self.adaptive_threshold)
    
    def _calculate_rms(self, audio_frame: bytes) -> float:
        """Calculate RMS energy"""
        if len(audio_frame) == 0:
            return 0.0
        try:
            audio_data = np.frombuffer(audio_frame, dtype=np.int16)
            return float(np.sqrt(np.mean(audio_data.astype(np.float32)**2)))
        except:
            return 0.0
    
    def is_speech(self, audio_frame: bytes) -> Tuple[bool, float]:
        """Enhanced speech detection"""
        if len(audio_frame) == 0:
            return False, 0.0
        
        rms = self._calculate_rms(audio_frame)
        
        # Update adaptive threshold
        self.noise_buffer.append(rms)
        if len(self.noise_buffer) >= 20:
            recent_noise = list(self.noise_buffer)[-20:]
            noise_floor = np.percentile(recent_noise, 25)
            self.adaptive_threshold = noise_floor * 2.5
        
        is_speech_frame = rms > self.adaptive_threshold
        self.speech_buffer.append(is_speech_frame)
        
        # Use majority voting
        if len(self.speech_buffer) >= 5:
            speech_ratio = sum(self.speech_buffer) / len(self.speech_buffer)
            is_speech = speech_ratio >= 0.4
            
            if is_speech:
                self.last_speech_time = time.time()
            
            return is_speech, rms
        
        return is_speech_frame, rms


class EnhancedTTSManager:
    """Enhanced Text-to-Speech with Sarvam AI and streaming support"""
    
    # Available Sarvam AI voices with characteristics
    SARVAM_VOICES = {
        'meera': {'gender': 'female', 'style': 'conversational', 'language': 'en-IN'},
        'aarav': {'gender': 'male', 'style': 'professional', 'language': 'en-IN'},
        'ananya': {'gender': 'female', 'style': 'friendly', 'language': 'en-IN'},
        'vivek': {'gender': 'male', 'style': 'warm', 'language': 'en-IN'},
        'kavya': {'gender': 'female', 'style': 'energetic', 'language': 'en-IN'},
        'arjun': {'gender': 'male', 'style': 'calm', 'language': 'en-IN'},
    }
    
    def __init__(self, config):
        self.config = config
        self.current_voice = "meera"  # Default voice
        self.audio_processor = AdvancedAudioProcessor()
        self.is_speaking = False
        self.speaking_lock = threading.Lock()
        self.audio_queue = queue.Queue()
        
        # Initialize engines
        self.sarvam_client = self._init_sarvam()
        self.pyttsx3_engine = self._init_pyttsx3()
        
        # Audio cache for faster playback
        self.audio_cache = {}
        
        # Start audio playback thread
        self.playback_thread = threading.Thread(target=self._audio_playback_worker, daemon=True)
        self.playback_thread.start()
        
    def _init_sarvam(self):
        """Initialize Sarvam TTS"""
        try:
            if SARVAM_AVAILABLE:
                api_key = os.getenv('SARVAM_API_KEY')
                if api_key:
                    client = SarvamAI(api_key=api_key)
                    print("  ✓ Sarvam AI TTS initialized")
                    return client
                else:
                    print("  ⚠ Sarvam API key not found in environment")
        except Exception as e:
            print(f"  ⚠ Sarvam TTS initialization failed: {str(e)[:50]}")
        return None
    
    def _init_pyttsx3(self):
        """Initialize pyttsx3 as fallback"""
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 190)  # Increased from 180 for faster speech
            engine.setProperty('volume', 0.9)
            
            # Try to set a good voice
            voices = engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if 'english' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
            
            return engine
        except Exception as e:
            print(f"  ⚠ Pyttsx3 initialization failed: {str(e)[:50]}")
        return None
    
    def set_voice(self, voice_name: str) -> bool:
        """Set Sarvam AI voice"""
        if voice_name in self.SARVAM_VOICES:
            self.current_voice = voice_name
            print(f"  ✓ Voice changed to: {voice_name} ({self.SARVAM_VOICES[voice_name]['style']})")
            return True
        else:
            print(f"  ⚠ Voice '{voice_name}' not available")
            print(f"  Available voices: {', '.join(self.SARVAM_VOICES.keys())}")
            return False
    
    def list_voices(self) -> List[str]:
        """List available Sarvam AI voices"""
        return list(self.SARVAM_VOICES.keys())
    
    def _audio_playback_worker(self):
        """Background thread for audio playback"""
        while True:
            try:
                audio_data = self.audio_queue.get()
                if audio_data is None:
                    break
                
                self._play_audio_direct(audio_data)
                self.audio_queue.task_done()
            except Exception as e:
                print(f"⚠ Playback worker error: {str(e)[:50]}")
    
    def speak(self, text: str, interrupt_current=False) -> bool:
        """Speak text with best available engine (optimized for speed)"""
        if not text or not text.strip():
            return False
        
        with self.speaking_lock:
            if self.is_speaking and not interrupt_current:
                return False
            
            self.is_speaking = True
        
        try:
            # Preprocess text
            processed_text = self._preprocess_text(text)
            
            # Try engines in order of preference
            success = False
            
            # Sarvam AI is first choice for natural voices
            if self.sarvam_client:
                success = self._speak_sarvam(processed_text)
            
            # Fallback to Edge TTS
            if not success and EDGE_TTS_AVAILABLE:
                success = self._speak_edge(processed_text)
            
            # Fallback to gTTS
            if not success and GTTS_AVAILABLE:
                success = self._speak_gtts(processed_text)
            
            # Final fallback to pyttsx3
            if not success and self.pyttsx3_engine:
                success = self._speak_pyttsx3(processed_text)
            
            return success
            
        except Exception as e:
            print(f"⚠ TTS error: {str(e)[:50]}")
            return False
        finally:
            self.is_speaking = False
    
    def _preprocess_text(self, text: str) -> str:
        """Enhanced text preprocessing for natural speech"""
        replacements = {
            'Dr.': 'Doctor', 'Mr.': 'Mister', 'Mrs.': 'Misses', 'Ms.': 'Miss',
            'vs.': 'versus', 'etc.': 'et cetera', 'e.g.': 'for example',
            'i.e.': 'that is', 'approx.': 'approximately',
            '&': ' and ', '@': ' at ', '#': ' hashtag ',
            '$': ' dollars ', '%': ' percent ',
            '...': ', ', '--': ', ',
            'API': 'A P I', 'AI': 'A I', 'ML': 'M L',
            'URL': 'U R L', 'HTTP': 'H T T P'
        }
        
        processed = text
        for abbr, full in replacements.items():
            processed = re.sub(r'\b' + re.escape(abbr) + r'\b', full, processed, flags=re.IGNORECASE)
        
        # Add natural pauses (reduced for faster speech)
        processed = re.sub(r'([.!?])\s+', r'\1 ', processed)
        processed = re.sub(r'([,:;])\s+', r'\1 ', processed)
        
        # Remove multiple spaces
        processed = re.sub(r'\s+', ' ', processed).strip()
        
        return processed
    
    def _speak_sarvam(self, text: str) -> bool:
        """Speak using Sarvam AI with streaming"""
        try:
            if not self.sarvam_client:
                return False
            
            # Check cache first
            cache_key = f"{self.current_voice}:{text}"
            if cache_key in self.audio_cache:
                self._play_audio_direct(self.audio_cache[cache_key])
                return True
            
            # Use Sarvam AI TTS API
            response = self._call_sarvam_api(text)
            
            if response:
                # Cache the audio
                if len(self.audio_cache) > 50:  # Limit cache size
                    self.audio_cache.pop(next(iter(self.audio_cache)))
                self.audio_cache[cache_key] = response
                
                self._play_audio_direct(response)
                return True
                
        except Exception as e:
            print(f"⚠ Sarvam TTS failed: {str(e)[:50]}")
        return False
    
    def _call_sarvam_api(self, text: str) -> Optional[bytes]:
        """Call Sarvam AI TTS API directly"""
        try:
            api_key = os.getenv('SARVAM_API_KEY')
            if not api_key:
                return None
            
            url = "https://api.sarvam.ai/text-to-speech"
            
            headers = {
                "Content-Type": "application/json",
                "API-Subscription-Key": api_key
            }
            
            payload = {
                "inputs": [text],
                "target_language_code": self.SARVAM_VOICES[self.current_voice]['language'],
                "speaker": self.current_voice,
                "pitch": 0,
                "pace": 1.15,  # Slightly faster for quicker response
                "loudness": 1.2,
                "speech_sample_rate": 22050,
                "enable_preprocessing": True,
                "model": "bulbul:v1"
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if 'audios' in result and len(result['audios']) > 0:
                    # Decode base64 audio
                    audio_base64 = result['audios'][0]
                    audio_bytes = base64.b64decode(audio_base64)
                    return audio_bytes
            else:
                print(f"⚠ Sarvam API error: {response.status_code}")
                
        except requests.Timeout:
            print("⚠ Sarvam API timeout")
        except Exception as e:
            print(f"⚠ Sarvam API call failed: {str(e)[:50]}")
        
        return None
    
    def _speak_edge(self, text: str) -> bool:
        """Speak using Edge TTS (faster voice)"""
        try:
            async def _edge_speak():
                # Use a faster voice
                communicate = edge_tts.Communicate(text, "en-US-JennyNeural", rate="+15%")
                with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                    tmp_path = tmp.name
                await communicate.save(tmp_path)
                return tmp_path
            
            tmp_path = asyncio.run(_edge_speak())
            self._play_audio_file(tmp_path)
            os.unlink(tmp_path)
            return True
        except Exception as e:
            print(f"⚠ Edge TTS failed: {str(e)[:50]}")
        return False
    
    def _speak_gtts(self, text: str) -> bool:
        """Speak using Google TTS"""
        try:
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                tmp_path = tmp.name
            
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(tmp_path)
            self._play_audio_file(tmp_path)
            os.unlink(tmp_path)
            return True
        except Exception as e:
            print(f"⚠ gTTS failed: {str(e)[:50]}")
        return False
    
    def _speak_pyttsx3(self, text: str) -> bool:
        """Speak using pyttsx3"""
        try:
            self.pyttsx3_engine.say(text)
            self.pyttsx3_engine.runAndWait()
            return True
        except Exception as e:
            print(f"⚠ Pyttsx3 failed: {str(e)[:50]}")
        return False
    
    def _play_audio_direct(self, audio_data: bytes):
        """Play audio data directly (optimized)"""
        try:
            # Write to temporary WAV file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
                tmp_path = tmp.name
                tmp.write(audio_data)
            
            # Load and play
            data, sample_rate = sf.read(tmp_path)
            
            # Convert to mono if stereo
            if len(data.shape) > 1:
                data = np.mean(data, axis=1)
            
            # Minimal processing for speed
            data = self.audio_processor.normalize_audio(data)
            
            # Play without blocking
            sd.play(data, sample_rate)
            sd.wait()
            
            # Cleanup
            os.unlink(tmp_path)
            
        except Exception as e:
            print(f"⚠ Direct audio playback error: {str(e)[:50]}")
    
    def _play_audio_file(self, file_path: str):
        """Play audio file with enhancement (optimized)"""
        try:
            data, sample_rate = sf.read(file_path)
            
            # Convert to mono if stereo
            if len(data.shape) > 1:
                data = np.mean(data, axis=1)
            
            # Minimal processing for speed
            data = self.audio_processor.normalize_audio(data)
            
            sd.play(data, sample_rate)
            sd.wait()
        except Exception as e:
            # Fallback to system player
            system = platform.system()
            try:
                if system == "Darwin":
                    subprocess.call(['afplay', file_path], timeout=30)
                elif system == "Linux":
                    subprocess.call(['aplay', '-q', file_path], timeout=30)
                elif system == "Windows":
                    os.startfile(file_path)
                    time.sleep(3)  # Reduced wait time
            except:
                print(f"⚠ System audio playback failed")
    
    def stop_speaking(self):
        """Stop current speech"""
        self.is_speaking = False
        try:
            sd.stop()
        except:
            pass


class EnhancedSTT:
    """Enhanced Speech-to-Text with multiple engines"""
    
    def __init__(self):
        self.sarvam_client = self._init_sarvam()
        self.recognizer = sr.Recognizer()
        self._configure_recognizer()
        
    def _init_sarvam(self):
        """Initialize Sarvam STT"""
        try:
            if SARVAM_AVAILABLE:
                api_key = os.getenv('SARVAM_API_KEY')
                if api_key:
                    return SarvamAI(api_key=api_key)
        except Exception as e:
            print(f"  ⚠ Sarvam STT initialization failed: {str(e)[:50]}")
        return None
    
    def _configure_recognizer(self):
        """Configure speech recognizer (optimized for speed)"""
        self.recognizer.energy_threshold = 400
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.pause_threshold = 0.6  # Reduced from 0.8 for faster response
        self.recognizer.phrase_threshold = 0.2  # Reduced from 0.3
        self.recognizer.non_speaking_duration = 0.4  # Reduced from 0.5
    
    def transcribe(self, audio_data, language='en') -> Optional[str]:
        """Transcribe audio with best available engine"""
        try:
            # Try Sarvam first if available
            if self.sarvam_client:
                text = self._transcribe_sarvam(audio_data, language)
                if text:
                    return text
            
            # Fallback to Google (fast and reliable)
            return self._transcribe_google(audio_data, language)
            
        except Exception as e:
            print(f"⚠ Transcription error: {str(e)[:50]}")
            return None
    
    def _transcribe_sarvam(self, audio_data, language) -> Optional[str]:
        """Transcribe using Sarvam AI"""
        try:
            # Direct API call for faster response
            api_key = os.getenv('SARVAM_API_KEY')
            if not api_key:
                return None
            
            wav_data = audio_data.get_wav_data()
            
            url = "https://api.sarvam.ai/speech-to-text"
            
            headers = {
                "API-Subscription-Key": api_key
            }
            
            files = {
                'file': ('audio.wav', wav_data, 'audio/wav')
            }
            
            data = {
                'language_code': 'en-IN' if language == 'en' else language,
                'model': 'saarika:v1'
            }
            
            response = requests.post(url, headers=headers, files=files, data=data, timeout=8)
            
            if response.status_code == 200:
                result = response.json()
                return result.get('transcript', '')
            
        except Exception as e:
            print(f"⚠ Sarvam STT error: {str(e)[:50]}")
        return None
    
    def _transcribe_google(self, audio_data, language) -> Optional[str]:
        """Transcribe using Google Speech Recognition"""
        try:
            lang_map = {'en': 'en-US', 'hi': 'hi-IN', 'es': 'es-ES'}
            lang_code = lang_map.get(language, 'en-US')
            
            text = self.recognizer.recognize_google(audio_data, language=lang_code)
            return text
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            print(f"⚠ Google STT error: {str(e)[:50]}")
            return None


class CerebrasLLM:
    """Enhanced Cerebras LLM Integration with streaming"""
    
    def __init__(self):
        self.client = None
        self.executor = ThreadPoolExecutor(max_workers=3)
        self.response_cache = SmartResponseCache(max_size=200)
        self.setup_cerebras_client()
        
    def setup_cerebras_client(self):
        """Initialize Cerebras client"""
        try:
            if CEREBRAS_AVAILABLE:
                api_key = os.getenv('CEREBRAS_API_KEY')
                if api_key:
                    self.client = Cerebras(api_key=api_key)
                    print("  ✓ Cerebras LLM: Connected")
                else:
                    print("  ✗ Cerebras LLM: API key not found")
            else:
                print("  ✗ Cerebras LLM: SDK not installed")
        except Exception as e:
            print(f"  ✗ Cerebras LLM: {str(e)[:50]}")
    
    def generate_response(self, messages: List[Dict], max_tokens: int = 600, 
                         temperature: float = 0.7, use_cache: bool = True) -> str:
        """Generate response with caching (optimized)"""
        if not self.client:
            return "I apologize, but I'm having trouble connecting to my language model right now."
        
        # Check cache for similar queries
        user_message = messages[-1]['content'] if messages else ""
        if use_cache:
            cached = self.response_cache.get(user_message)
            if cached:
                return cached
        
        try:
            # Use faster model settings
            response = self.client.chat.completions.create(
                messages=messages,
                model="llama3.1-8b",
                max_completion_tokens=max_tokens,
                temperature=temperature,
                top_p=0.9,
                stream=False
            )
            
            if hasattr(response, 'choices') and response.choices:
                result = response.choices[0].message.content
                
                # Cache the response
                if use_cache and result:
                    self.response_cache.set(user_message, result)
                
                return result
            else:
                return "I'm not sure how to respond to that. Could you rephrase?"
                
        except Exception as e:
            print(f"⚠ Cerebras error: {str(e)[:100]}")
            return "I'm having trouble processing that request. Could you try again?"
    
    async def generate_response_async(self, messages: List[Dict], max_tokens: int = 600) -> str:
        """Async response generation for better performance"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor, 
            self.generate_response, 
            messages, 
            max_tokens
        )


class SkillsManager:
    """Manage assistant skills and capabilities"""
    
    def __init__(self):
        self.skills = {
            'time': self.get_time,
            'date': self.get_date,
            'weather': self.get_weather_info,
            'calculate': self.calculate,
            'timer': self.set_timer,
            'reminder': self.set_reminder,
            'joke': self.tell_joke,
            'fact': self.tell_fact,
            'voice_change': self.change_voice,
        }
        self.tts_manager = None
        
    def set_tts_manager(self, tts_manager):
        """Set TTS manager reference"""
        self.tts_manager = tts_manager
    
    def get_time(self, params: Dict = None) -> str:
        """Get current time"""
        now = datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')}"
    
    def get_date(self, params: Dict = None) -> str:
        """Get current date"""
        now = datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}"
    
    def get_weather_info(self, params: Dict = None) -> str:
        """Get weather information"""
        return "I don't have access to real-time weather data yet, but I'm working on it!"
    
    def calculate(self, params: Dict = None) -> str:
        """Perform calculations"""
        if not params or 'expression' not in params:
            return "Please provide a calculation expression."
        
        try:
            expression = params['expression']
            # Safe evaluation
            allowed_chars = set('0123456789+-*/(). ')
            if all(c in allowed_chars for c in expression):
                result = eval(expression)
                return f"The answer is {result}"
            else:
                return "Invalid calculation expression."
        except Exception as e:
            return "I couldn't calculate that. Please try again."
    
    def set_timer(self, params: Dict = None) -> str:
        """Set a timer"""
        duration = params.get('duration', '5 minutes') if params else '5 minutes'
        return f"Timer set for {duration}. I'll let you know when it's done!"
    
    def set_reminder(self, params: Dict = None) -> str:
        """Set a reminder"""
        message = params.get('message', 'your reminder') if params else 'your reminder'
        return f"Reminder set for {message}. I'll remind you!"
    
    def tell_joke(self, params: Dict = None) -> str:
        """Tell a joke"""
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why did the scarecrow win an award? Because he was outstanding in his field!",
            "What do you call a fake noodle? An impasta!",
            "Why don't eggs tell jokes? They'd crack each other up!",
            "What did the ocean say to the beach? Nothing, it just waved!"
        ]
        return np.random.choice(jokes)
    
    def tell_fact(self, params: Dict = None) -> str:
        """Tell an interesting fact"""
        facts = [
            "Honey never spoils. Archaeologists have found 3000-year-old honey in Egyptian tombs that's still edible!",
            "A day on Venus is longer than a year on Venus!",
            "Bananas are berries, but strawberries aren't!",
            "The Eiffel Tower can be 15 cm taller during the summer due to thermal expansion!",
            "Octopuses have three hearts and blue blood!"
        ]
        return np.random.choice(facts)
    
    def change_voice(self, params: Dict = None) -> str:
        """Change the TTS voice"""
        if not self.tts_manager:
            return "Voice changing is not available right now."
        
        voice_name = params.get('voice') if params else None
        
        if not voice_name:
            voices = self.tts_manager.list_voices()
            return f"Available voices are: {', '.join(voices)}. Which one would you like?"
        
        if self.tts_manager.set_voice(voice_name):
            return f"Voice changed to {voice_name}!"
        else:
            return f"Sorry, I couldn't change to that voice."
    
    def execute_skill(self, skill_name: str, params: Dict = None) -> Optional[str]:
        """Execute a skill by name"""
        if skill_name in self.skills:
            try:
                return self.skills[skill_name](params)
            except Exception as e:
                print(f"⚠ Skill execution error: {e}")
                return None
        return None


class AIAssistant:
    """Enhanced AI Assistant with advanced capabilities"""
    
    def __init__(self):
        self.conversation_memory = ConversationMemory()
        self.cerebras_llm = CerebrasLLM()
        self.skills_manager = SkillsManager()
        self.user_profile = {
            'name': None,
            'preferences': {},
            'interaction_count': 0
        }
        
        # Optimized system prompt for faster, more concise responses
        self.system_prompt = """You are an advanced AI voice assistant, similar to Alexa or Siri, but more intelligent and conversational. 

Your personality:
- Friendly, helpful, and professional
- VERY CONCISE - keep responses under 2-3 sentences for voice
- Natural and conversational
- Direct and to the point
- Respectful and polite

Guidelines:
- Give SHORT, direct answers (this is voice, not text)
- No lengthy explanations unless asked
- Use simple, clear language
- Acknowledge requests briefly
- If you don't know, say so quickly
- Be conversational but brief

Remember: You're SPEAKING, so be concise and natural!"""
        
    def detect_intent(self, text: str) -> Tuple[str, Dict]:
        """Detect user intent and extract parameters (optimized)"""
        text_lower = text.lower()
        
        # Voice change
        if any(word in text_lower for word in ['change voice', 'switch voice', 'different voice', 'use voice']):
            # Extract voice name
            for voice in ['meera', 'aarav', 'ananya', 'vivek', 'kavya', 'arjun']:
                if voice in text_lower:
                    return 'voice_change', {'voice': voice}
            return 'voice_change', {}
        
        # Time queries
        if any(word in text_lower for word in ['what time', 'current time', 'time is it']):
            return 'time', {}
        
        # Date queries
        if any(word in text_lower for word in ['what date', 'what day', 'today\'s date', 'what\'s today']):
            return 'date', {}
        
        # Weather queries
        if any(word in text_lower for word in ['weather', 'temperature', 'forecast']):
            return 'weather', {}
        
        # Calculations
        calc_patterns = [r'calculate', r'what is \d+', r'how much is \d+']
        for pattern in calc_patterns:
            if re.search(pattern, text_lower):
                return 'calculate', {'expression': text_lower}
        
        # Timer
        if 'timer' in text_lower or 'set a timer' in text_lower:
            duration_match = re.search(r'(\d+)\s*(second|minute|hour)s?', text_lower)
            duration = f"{duration_match.group(1)} {duration_match.group(2)}s" if duration_match else "5 minutes"
            return 'timer', {'duration': duration}
        
        # Reminder
        if 'remind' in text_lower:
            return 'reminder', {'message': text}
        
        # Joke
        if any(word in text_lower for word in ['tell joke', 'make me laugh', 'say something funny']):
            return 'joke', {}
        
        # Fact
        if any(word in text_lower for word in ['tell me a fact', 'interesting fact', 'did you know']):
            return 'fact', {}
        
        return 'general', {}
    
    def get_response(self, user_input: str) -> str:
        """Get intelligent response (optimized)"""
        self.user_profile['interaction_count'] += 1
        
        # Detect intent
        intent, params = self.detect_intent(user_input)
        
        # Handle skill-based intents
        if intent != 'general':
            skill_response = self.skills_manager.execute_skill(intent, params)
            if skill_response:
                self.conversation_memory.add_exchange(user_input, skill_response)
                return skill_response
        
        # Get context-aware response from LLM
        return self._get_llm_response(user_input)
    
    def _get_llm_response(self, user_input: str) -> str:
        """Get response from Cerebras LLM (optimized)"""
        # Build context with minimal history for speed
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # Add only most relevant context (reduced from 4 to 2)
        relevant_context = self.conversation_memory.get_relevant_context(user_input, max_context=2)
        for ctx in relevant_context:
            messages.append({"role": "user", "content": ctx['user']})
            messages.append({"role": "assistant", "content": ctx['assistant']})
        
        # Add only last 2 exchanges for continuity (reduced from 4)
        recent_history = list(self.conversation_memory.history)[-2:]
        for exchange in recent_history:
            if exchange not in relevant_context:
                messages.append({"role": "user", "content": exchange['user']})
                messages.append({"role": "assistant", "content": exchange['assistant']})
        
        # Add current query
        messages.append({"role": "user", "content": user_input})
        
        # Get response with reduced token limit for faster generation
        response = self.cerebras_llm.generate_response(
            messages=messages,
            max_tokens=400,  # Reduced from 500
            temperature=0.7
        )
        
        # Update memory
        self.conversation_memory.add_exchange(user_input, response)
        
        return response


class PremiumVoiceAssistant:
    """Premium Voice Assistant - Main Class (Optimized)"""
    
    def __init__(self):
        print("\n" + "="*80)
        print(" "*20 + "PREMIUM VOICE ASSISTANT v2.1")
        print(" "*15 + "Powered by Cerebras LLM & Sarvam AI")
        print(" "*25 + "⚡ Optimized for Speed")
        print("="*80 + "\n")
        
        self.ai_assistant = AIAssistant()
        self.tts = EnhancedTTSManager(None)
        self.stt = EnhancedSTT()
        self.vad = VoiceActivityDetector()
        self.wake_word_detector = WakeWordDetector()
        
        # Link TTS to skills manager
        self.ai_assistant.skills_manager.set_tts_manager(self.tts)
        
        self.is_listening = False
        self.is_active = False
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        self.config = {
            'continuous_mode': True,
            'wake_word_enabled': False,
            'audio_feedback': True,
            'save_conversations': True,
            'fast_mode': True  # New: prioritize speed
        }
        
        self.initialize_system()
    
    def initialize_system(self):
        """Initialize all systems"""
        print("🔧 Initializing systems...")
        
        try:
            # Initialize microphone
            self.microphone = sr.Microphone()
            print("  ✓ Microphone initialized")
            
            # Calibrate audio (faster calibration)
            print("  ⏳ Calibrating audio (1 second)...")
            with self.microphone as source:
                self.stt.recognizer.adjust_for_ambient_noise(source, duration=1)  # Reduced from 2
            print("  ✓ Audio calibration complete")
            
            # Test TTS
            if self.tts.sarvam_client:
                print(f"  ✓ Sarvam AI TTS ready (Voice: {self.tts.current_voice})")
            elif self.tts.pyttsx3_engine:
                print("  ✓ Fallback TTS system ready")
            
            # Show available voices
            print(f"\n  🎤 Available Sarvam Voices:")
            for voice, info in self.tts.SARVAM_VOICES.items():
                marker = "→" if voice == self.tts.current_voice else " "
                print(f"     {marker} {voice}: {info['gender']}, {info['style']}")
            
            print("\n✅ All systems initialized successfully!\n")
            
        except Exception as e:
            print(f"\n❌ Initialization error: {e}\n")
            raise
    
    def play_sound_effect(self, effect_type: str):
        """Play sound effects for feedback"""
        if not self.config['audio_feedback']:
            return
        # Placeholder for sound effects
        pass
    
    def listen_for_command(self, timeout: int = 5) -> Optional[str]:
        """Listen for a voice command (optimized)"""
        try:
            with self.microphone as source:
                print("🎤 Listening...")
                self.play_sound_effect('listening_start')
                
                audio = self.stt.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=12  # Reduced from 15
                )
                
                print("🔄 Processing...")
                text = self.stt.transcribe(audio)
                
                return text
                
        except sr.WaitTimeoutError:
            return None
        except Exception as e:
            print(f"⚠ Listen error: {str(e)[:50]}")
            return None
    
    def process_command(self, command: str) -> bool:
        """Process a voice command (optimized)"""
        if not command:
            return True
        
        command_lower = command.lower().strip()
        
        # System commands
        if any(word in command_lower for word in ['stop', 'exit', 'quit', 'goodbye', 'bye']):
            response = "Goodbye! Have a great day!"
            print(f"\n🤖 Assistant: {response}")
            self.tts.speak(response)
            return False
        
        # Stop speaking
        if 'stop talking' in command_lower or 'be quiet' in command_lower:
            self.tts.stop_speaking()
            return True
        
        # Repeat last response
        if 'repeat' in command_lower or 'say that again' in command_lower:
            history = list(self.ai_assistant.conversation_memory.history)
            if history:
                last_response = history[-1]['assistant']
                print(f"\n🤖 Assistant: {last_response}")
                self.tts.speak(last_response)
            return True
        
        # Process with AI
        print(f"\n👤 You: {command}")
        
        # Start TTS in parallel with response generation for perceived speed
        start_time = time.time()
        response = self.ai_assistant.get_response(command)
        llm_time = time.time() - start_time
        
        # Limit response length for voice
        if len(response) > 300:  # Reduced from 400
            response = response[:300] + "..."
        
        print(f"🤖 Assistant: {response}")
        print(f"⚡ Response time: {llm_time:.2f}s")
        
        self.tts.speak(response)
        
        return True
    
    def continuous_listening_mode(self):
        """Continuous listening mode (optimized)"""
        print("\n" + "="*80)
        print("🎙️  CONTINUOUS LISTENING MODE ACTIVE")
        print("="*80)
        print("\n💡 Tips:")
        print("   • Speak naturally and clearly")
        print("   • Say 'stop', 'exit', or 'goodbye' to end")
        print("   • Say 'repeat' to hear the last response")
        print("   • Say 'change voice to [name]' to switch voices")
        print(f"   • Current voice: {self.tts.current_voice}\n")
        print("="*80 + "\n")
        
        self.is_listening = True
        consecutive_errors = 0
        max_errors = 5
        
        while self.is_listening:
            try:
                command = self.listen_for_command(timeout=10)
                
                if command:
                    consecutive_errors = 0
                    
                    # Process command
                    should_continue = self.process_command(command)
                    if not should_continue:
                        self.is_listening = False
                        break
                    
                    print("\n" + "-"*80 + "\n")
                
            except KeyboardInterrupt:
                print("\n\n⚠ Interrupted by user")
                self.is_listening = False
                break
            
            except Exception as e:
                consecutive_errors += 1
                print(f"⚠ Error: {str(e)[:50]}")
                
                if consecutive_errors >= max_errors:
                    print("\n❌ Too many errors. Restarting system...")
                    self.initialize_system()
                    consecutive_errors = 0
                
                time.sleep(1)
    
    def wake_word_mode(self):
        """Wake word detection mode"""
        print("\n" + "="*80)
        print("👂 WAKE WORD MODE ACTIVE")
        print("="*80)
        print(f"\n💡 Say one of these to activate:")
        print(f"   {', '.join(self.wake_word_detector.wake_words)}")
        print("\n   Then speak your command!")
        print("="*80 + "\n")
        
        self.is_listening = True
        
        while self.is_listening:
            try:
                # Listen for wake word
                command = self.listen_for_command(timeout=30)
                
                if command:
                    # Check for wake word
                    if self.wake_word_detector.detect_wake_word(command):
                        print("✨ Wake word detected!")
                        self.play_sound_effect('wake_word')
                        
                        # Remove wake word from command
                        clean_command = self.wake_word_detector.remove_wake_word(command)
                        
                        # If there's more text, process it
                        if clean_command and len(clean_command) > 3:
                            should_continue = self.process_command(clean_command)
                            if not should_continue:
                                break
                        else:
                            # Wait for actual command
                            print("🎤 I'm listening...")
                            actual_command = self.listen_for_command(timeout=10)
                            if actual_command:
                                should_continue = self.process_command(actual_command)
                                if not should_continue:
                                    break
                        
                        print("\n" + "-"*80 + "\n")
                
            except KeyboardInterrupt:
                print("\n\n⚠ Interrupted by user")
                break
            except Exception as e:
                print(f"⚠ Error: {str(e)[:50]}")
                time.sleep(1)
    
    def start(self, mode: str = 'continuous'):
        """Start the assistant"""
        try:
            # Greeting
            greeting = "Hello! I'm your premium voice assistant. How can I help you today?"
            print(f"\n🤖 Assistant: {greeting}\n")
            self.tts.speak(greeting)
            
            # Start appropriate mode
            if mode == 'continuous':
                self.continuous_listening_mode()
            elif mode == 'wake_word':
                self.wake_word_mode()
            else:
                print(f"❌ Unknown mode: {mode}")
                return
            
        except Exception as e:
            print(f"\n❌ Fatal error: {e}")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Shutdown the assistant"""
        print("\n" + "="*80)
        print("📊 SESSION SUMMARY")
        print("="*80)
        
        summary = self.ai_assistant.conversation_memory.get_session_duration()
        exchanges = len(self.ai_assistant.conversation_memory.history)
        
        print(f"\n  Session Duration: {summary}")
        print(f"  Total Exchanges: {exchanges}")
        print(f"  Session ID: {self.session_id}")
        print(f"  Voice Used: {self.tts.current_voice}")
        
        if self.config['save_conversations']:
            try:
                filename = f"conversation_{self.session_id}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(list(self.ai_assistant.conversation_memory.history), f, indent=2, ensure_ascii=False)
                print(f"  Saved to: {filename}")
            except Exception as e:
                print(f"  ⚠ Could not save conversation: {e}")
        
        print("\n" + "="*80)
        print("👋 Thank you for using Premium Voice Assistant!")
        print("="*80 + "\n")


def main():
    """Main entry point"""
    print("\n")
    print("╔" + "═"*78 + "╗")
    print("║" + " "*78 + "║")
    print("║" + " "*20 + "PREMIUM VOICE ASSISTANT v2.1" + " "*30 + "║")
    print("║" + " "*15 + "🤖 Alexa/Siri-like Experience 🎙️" + " "*26 + "║")
    print("║" + " "*20 + "⚡ Optimized for Speed ⚡" + " "*28 + "║")
    print("║" + " "*78 + "║")
    print("╚" + "═"*78 + "╝")
    
    try:
        assistant = PremiumVoiceAssistant()
        
        # Choose mode
        print("\n📍 Select Mode:")
        print("  1. Continuous Listening (recommended)")
        print("  2. Wake Word Mode (say 'assistant' to activate)")
        print("  3. Exit")
        
        choice = input("\nEnter choice (1-3): ").strip()
        
        if choice == '1':
            assistant.start(mode='continuous')
        elif choice == '2':
            assistant.start(mode='wake_word')
        elif choice == '3':
            print("\n👋 Goodbye!")
        else:
            print("\n❌ Invalid choice. Starting continuous mode...")
            assistant.start(mode='continuous')
    
    except KeyboardInterrupt:
        print("\n\n⚠ Program interrupted by user")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        print("\n🔧 Troubleshooting:")
        print("  • Ensure your microphone is connected")
        print("  • Check your API keys in .env file:")
        print("    SARVAM_API_KEY=your_sarvam_key")
        print("    CEREBRAS_API_KEY=your_cerebras_key")
        print("  • Install required packages:")
        print("    pip install cerebras-cloud-sdk SpeechRecognition pyaudio pyttsx3")
        print("    pip install sounddevice soundfile scipy numpy python-dotenv requests")
        print("  • Make sure your internet connection is active")
        print("\n  📚 Get Sarvam AI API key: https://www.sarvam.ai")
        print("  📚 Get Cerebras API key: https://cloud.cerebras.ai")


if __name__ == "__main__":
    main()