import { useState, useEffect, useCallback, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Hand, ArrowLeft, Volume2, Heart, Sparkles, Settings } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { SignDisplay } from '@/components/SignDisplay';
import { TranscriptionCard } from '@/components/TranscriptionCard';
import { TranscriptionControls } from '@/components/TranscriptionControls';
import { LanguageToggle } from '@/components/LanguageToggle';
import { EmotionControls } from '@/components/EmotionControls';
import { useLanguage } from '@/contexts/LanguageContext';

// Mock sentences for demo when mic not wired yet
const mockSentences = [
  "Hello, how can I help you today?",
  "Thank you for your patience.",
  "Please wait here for a moment.",
  "Can you write that down for me?",
  "I'm so happy to see you!",
  "I'm sorry about the delay.",
  "This is amazing news!",
  "Please help me with this."
];

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

type ApiSign = {
  gloss: string;
  image_url?: string | null;
  exists: boolean;
  emotion_enhanced?: boolean;
  emotion?: string;
  similarity?: number;
  source?: string;
};

type ApiResponse = {
  captions: { original: string; translated: string };
  gloss: string[];
  signs: ApiSign[];
  emotion_metadata?: {
    emotion_enhanced: boolean;
    auto_detect_emotion: boolean;
    available_emotions: string[];
  };
};

type EmotionOption = {
  value: string;
  label: string;
  emoji: string;
};

const EMOTION_OPTIONS: EmotionOption[] = [
  { value: 'auto', label: 'Auto Detect', emoji: '🤖' },
  { value: 'neutral', label: 'Neutral', emoji: '😐' },
  { value: 'happy', label: 'Happy', emoji: '😊' },
  { value: 'sad', label: 'Sad', emoji: '😢' },
  { value: 'grateful', label: 'Grateful', emoji: '🙏' },
  { value: 'excited', label: 'Excited', emoji: '🤩' },
  { value: 'surprised', label: 'Surprised', emoji: '😲' },
  { value: 'angry', label: 'Angry', emoji: '😠' },
  { value: 'confused', label: 'Confused', emoji: '😕' },
];

// Convert text to gloss (simplified ISL grammar)
function textToGloss(text: string): string[] {
  const stopWords = ['is', 'am', 'are', 'the', 'a', 'an', 'to', 'for', 'of', 'in', 'on', 'at', 'can', 'will', 'would', 'could', 'should'];
  const words = text.toLowerCase().replace(/[^\w\s]/g, '').split(/\s+/);
  return words
    .filter(word => !stopWords.includes(word) && word.length > 0)
    .map(word => word.toUpperCase());
}

export default function Translation() {
  const navigate = useNavigate();
  const { t } = useLanguage();
  const [isListening, setIsListening] = useState(false);
  const [transcription, setTranscription] = useState('');
  const [currentSign, setCurrentSign] = useState<string | undefined>();
  const [currentImageUrl, setCurrentImageUrl] = useState<string | undefined>();
  const [gloss, setGloss] = useState<string | undefined>();
  const [signIndex, setSignIndex] = useState(0);
  const [glossArray, setGlossArray] = useState<string[]>([]);
  const [signResults, setSignResults] = useState<ApiSign[]>([]);
  const [captions, setCaptions] = useState<ApiResponse['captions'] | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedEmotion, setSelectedEmotion] = useState<string>('auto');
  const [emotionEnabled, setEmotionEnabled] = useState(true);
  const [showEmotionControls, setShowEmotionControls] = useState(false);
  const [emotionStats, setEmotionStats] = useState<{enhanced: number, total: number}>({enhanced: 0, total: 0});
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

  // Load available emotions on component mount
  useEffect(() => {
    const loadEmotions = async () => {
      try {
        const response = await fetch(`${API_BASE}/api/emotions`);
        if (response.ok) {
          const data = await response.json();
          console.log('Available emotions:', data.emotions);
        }
      } catch (err) {
        console.warn('Could not load emotions:', err);
      }
    };
    loadEmotions();
  }, []);

  const fetchFromBackend = useCallback(async (text: string) => {
    const form = new FormData();
    form.append('text', text);
    form.append('apply_emotion', emotionEnabled.toString());
    if (selectedEmotion !== 'auto') {
      form.append('emotion', selectedEmotion);
    }
    form.append('auto_detect_emotion', (selectedEmotion === 'auto').toString());
    
    setIsLoading(true);
    setError(null);

    try {
      // Use the enhanced emotion endpoint
      const res = await fetch(`${API_BASE}/api/emotion-translate`, {
        method: 'POST',
        body: form,
      });

      if (!res.ok) {
        throw new Error(`Backend error (${res.status})`);
      }

      const data = (await res.json()) as ApiResponse;
      setCaptions(data.captions);
      setGlossArray(data.gloss || []);
      setGloss((data.gloss || []).join(' '));
      setSignIndex(0);
      setSignResults(data.signs || []);
      setTranscription(data.captions?.original || text);
      
      // Update emotion stats
      const enhanced = data.signs?.filter(s => s.emotion_enhanced).length || 0;
      const total = data.signs?.length || 0;
      setEmotionStats({enhanced, total});
      
    } catch (err) {
      setError('Unable to reach backend. Please try again.');
      // Fallback to local gloss for at least a visual cue
      const localGloss = textToGloss(text);
      setGlossArray(localGloss);
      setGloss(localGloss.join(' '));
      setSignResults([]);
      setEmotionStats({enhanced: 0, total: 0});
    } finally {
      setIsLoading(false);
    }
  }, [emotionEnabled, selectedEmotion]);

  const fetchAudioFromBackend = useCallback(async (blob: Blob) => {
    const form = new FormData();
    form.append('audio', blob, 'speech.webm');
    form.append('apply_emotion', emotionEnabled.toString());
    if (selectedEmotion !== 'auto') {
      form.append('emotion', selectedEmotion);
    }
    form.append('auto_detect_emotion', (selectedEmotion === 'auto').toString());
    
    setIsLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_BASE}/api/emotion-translate`, {
        method: 'POST',
        body: form,
      });

      if (!res.ok) {
        throw new Error(`Backend error (${res.status})`);
      }

      const data = (await res.json()) as ApiResponse;
      setCaptions(data.captions);
      setGlossArray(data.gloss || []);
      setGloss((data.gloss || []).join(' '));
      setSignIndex(0);
      setSignResults(data.signs || []);
      setTranscription(data.captions?.original || '');
      
      // Update emotion stats
      const enhanced = data.signs?.filter(s => s.emotion_enhanced).length || 0;
      const total = data.signs?.length || 0;
      setEmotionStats({enhanced, total});
      
    } catch (err) {
      setError('Unable to reach backend. Please try again.');
      setSignResults([]);
      setEmotionStats({enhanced: 0, total: 0});
    } finally {
      setIsLoading(false);
    }
  }, [emotionEnabled, selectedEmotion]);

  // Simulate speech recognition
  const startListening = useCallback(async () => {
    setIsListening(true);
    setTranscription('');
    setCurrentSign(undefined);
    setCurrentImageUrl(undefined);
    setGloss(undefined);
    setSignResults([]);
    setCaptions(null);
    setError(null);

    if (!navigator.mediaDevices?.getUserMedia) {
      setError('Microphone not supported in this browser.');
      setIsListening(false);
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
      chunksRef.current = [];

      recorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        setIsListening(false);
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
        chunksRef.current = [];
        if (blob.size < 16000) {
          setError('Audio too short, please speak for a few seconds.');
          return;
        }
        fetchAudioFromBackend(blob);
      };

      mediaRecorderRef.current = recorder;
      recorder.start(); // single chunk; we send once on stop
    } catch (err) {
      setError('Microphone access denied or unavailable. Using fallback text demo.');
      setIsListening(false);

      // Fallback to mock text demo
      const randomSentence = mockSentences[Math.floor(Math.random() * mockSentences.length)];
      fetchFromBackend(randomSentence);
    }
  }, [fetchAudioFromBackend, fetchFromBackend]);

  const stopListening = useCallback(() => {
    const recorder = mediaRecorderRef.current;
    if (recorder && recorder.state !== 'inactive') {
      recorder.stop();
    } else {
      setIsListening(false);
    }
  }, []);

  // Cycle through signs with emotion information
  useEffect(() => {
    const active = signResults.length > 0 ? signResults : glossArray.map(g => ({ gloss: g, image_url: undefined, exists: false }));

    if (active.length > 0 && signIndex < active.length) {
      const item = active[signIndex];
      setCurrentSign(item.gloss);
      setCurrentImageUrl(item.image_url ? `${API_BASE}${item.image_url}` : undefined);
      const timer = setTimeout(() => {
        setSignIndex(prev => prev + 1);
      }, 2000); // Slightly longer to show emotion info
      return () => clearTimeout(timer);
    }
  }, [glossArray, signIndex, signResults]);

  return (
    <div className="min-h-screen flex flex-col bg-background">
      {/* Skip link */}
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      {/* Header */}
      <header className="w-full py-4 px-4 lg:px-6 border-b border-border">
        <div className="container flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button 
              variant="ghost" 
              size="icon" 
              onClick={() => navigate('/')}
              aria-label="Go back home"
            >
              <ArrowLeft className="w-5 h-5" />
            </Button>
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                <Hand className="w-5 h-5 text-primary-foreground" />
              </div>
              <span className="text-lg font-bold text-foreground">SCRIBE</span>
              {emotionEnabled && (
                <div className="flex items-center gap-1 px-2 py-1 bg-pink-100 dark:bg-pink-900 rounded-full">
                  <Heart className="w-3 h-3 text-pink-600" />
                  <span className="text-xs text-pink-600 font-medium">AI Emotions</span>
                </div>
              )}
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setShowEmotionControls(!showEmotionControls)}
              aria-label="Toggle emotion controls"
            >
              <Settings className="w-5 h-5" />
            </Button>
            <LanguageToggle />
          </div>
        </div>
      </header>

      {/* Emotion Controls Panel */}
      {showEmotionControls && (
        <div className="w-full p-4 bg-muted/50 border-b border-border">
          <EmotionControls
            selectedEmotion={selectedEmotion}
            onEmotionChange={setSelectedEmotion}
            emotionEnabled={emotionEnabled}
            onEmotionToggle={setEmotionEnabled}
            emotionOptions={EMOTION_OPTIONS}
            stats={emotionStats}
          />
        </div>
      )}

      {/* Main content */}
      <main id="main-content" className="flex-1 flex flex-col lg:flex-row">
        {/* Sign Display Area - 60% */}
        <div className="flex-1 lg:w-[60%] p-4 lg:p-8 flex items-center justify-center bg-muted/30">
          <div className="w-full max-w-xl">
            <SignDisplay 
              currentSign={currentSign} 
              gloss={gloss} 
              imageUrl={currentImageUrl}
              emotionInfo={signResults[signIndex] ? {
                emotion: signResults[signIndex].emotion,
                enhanced: signResults[signIndex].emotion_enhanced || false,
                similarity: signResults[signIndex].similarity
              } : undefined}
            />
          </div>
        </div>

        {/* Controls Area - 40% */}
        <div className="lg:w-[40%] p-4 lg:p-8 flex flex-col gap-6 border-t lg:border-t-0 lg:border-l border-border overflow-auto">
          <TranscriptionCard text={transcription} isListening={isListening} />
          
          <TranscriptionControls
            isListening={isListening}
            onStartListening={startListening}
            onStopListening={stopListening}
          />

          {/* Quick Emotion Test Buttons */}
          <div className="grid grid-cols-2 gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => fetchFromBackend("Thank you so much!")}
              className="text-xs"
            >
              <span className="mr-1">🙏</span>
              Test Grateful
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => fetchFromBackend("Hello everyone!")}
              className="text-xs"
            >
              <span className="mr-1">😊</span>
              Test Happy
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => fetchFromBackend("I'm sorry")}
              className="text-xs"
            >
              <span className="mr-1">😢</span>
              Test Sad
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => fetchFromBackend("This is amazing!")}
              className="text-xs"
            >
              <span className="mr-1">🤩</span>
              Test Excited
            </Button>
          </div>

          {captions && (
            <div className="p-4 border border-border rounded-xl bg-background">
              <p className="text-body-md text-foreground"><strong>Original:</strong> {captions.original}</p>
              <p className="text-body-md text-foreground mt-2"><strong>Translated:</strong> {captions.translated}</p>
              {emotionStats.total > 0 && (
                <div className="mt-2 flex items-center gap-2 text-sm text-muted-foreground">
                  <Sparkles className="w-4 h-4" />
                  <span>{emotionStats.enhanced}/{emotionStats.total} signs enhanced with emotions</span>
                </div>
              )}
            </div>
          )}

          {error && (
            <div className="p-3 rounded-lg bg-destructive/10 text-destructive text-body-sm border border-destructive/30">
              {error}
            </div>
          )}

          {isLoading && (
            <div className="flex items-center gap-2 text-muted-foreground text-body-sm">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary"></div>
              <span>Processing with AI emotions...</span>
            </div>
          )}

          {/* Speak For Me Link */}
          <Button
            variant="outline"
            size="lg"
            onClick={() => navigate('/speak')}
            className="w-full"
          >
            <Volume2 className="w-5 h-5" />
            {t('speakForMe.title')}
          </Button>
        </div>
      </main>
    </div>
  );
}
