import { useState, useEffect, useCallback, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Hand, ArrowLeft, Volume2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { SignDisplay } from '@/components/SignDisplay';
import { TranscriptionCard } from '@/components/TranscriptionCard';
import { TranscriptionControls } from '@/components/TranscriptionControls';
import { LanguageToggle } from '@/components/LanguageToggle';
import { useLanguage } from '@/contexts/LanguageContext';

// Google Translate API Key
const GOOGLE_TRANSLATE_API_KEY = "AIzaSyAxwErPruXdizflQ5TagytAhz1hudnlxCM";

// Mock sentences for demo when mic not wired yet
const mockSentences = [
  "Hello, how can I help you today?",
  "Thank you for your patience.",
  "Please wait here for a moment.",
  "Can you write that down for me?",
];

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

type ApiSign = {
  gloss: string;
  image_url?: string | null;
  exists: boolean;
};

type ApiResponse = {
  captions: { 
    original: string; 
    translated: string;
    english?: string;
    hindi?: string;
  };
  gloss: string[];
  gloss_source?: string;
  signs: ApiSign[];
  detected_language?: string;
};

// =============================================================================
// GOOGLE TRANSLATE API HELPER (for Hindi translations in frontend)
// =============================================================================

async function googleTranslate(text: string, sourceLang: string, targetLang: string): Promise<string> {
  try {
    const response = await fetch(
      `https://translation.googleapis.com/language/translate/v2?key=${GOOGLE_TRANSLATE_API_KEY}`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ q: text, source: sourceLang, target: targetLang }),
      }
    );
    const data = await response.json();
    return data?.data?.translations?.[0]?.translatedText || text;
  } catch (error) {
    console.error('Google Translate error:', error);
    return text;
  }
}

// Convert text to gloss (simplified ISL grammar)
function textToGloss(text: string): string[] {
  const stopWords = ['is', 'am', 'are', 'the', 'a', 'an', 'to', 'for', 'of', 'in', 'on', 'at', 'can', 'will', 'would', 'could', 'should'];
  const words = text.toLowerCase().replace(/[^\w\s]/g, '').split(/\s+/);
  return words
    .filter(word => !stopWords.includes(word) && word.length > 0)
    .map(word => word.toUpperCase());
}

// Extend Window interface for SpeechRecognition
declare global {
  interface Window {
    SpeechRecognition: typeof SpeechRecognition;
    webkitSpeechRecognition: typeof SpeechRecognition;
  }
}

export default function Translation() {
  const navigate = useNavigate();
  const { t, language: uiLanguage } = useLanguage();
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
  const [inputLanguage, setInputLanguage] = useState<'en' | 'hi'>('hi'); // Default to Hindi for STT
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const recognitionRef = useRef<SpeechRecognition | null>(null);

  const fetchFromBackend = useCallback(async (text: string) => {
    const form = new FormData();
    form.append('text', text);
    setIsLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_BASE}/api/translate`, {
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
    } catch (err) {
      setError('Unable to reach backend. Please try again.');
      // Fallback to local gloss for at least a visual cue
      const localGloss = textToGloss(text);
      setGlossArray(localGloss);
      setGloss(localGloss.join(' '));
      setSignResults([]);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const fetchAudioFromBackend = useCallback(async (blob: Blob) => {
    const form = new FormData();
    form.append('audio', blob, 'speech.webm');
    setIsLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_BASE}/api/translate`, {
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
    } catch (err) {
      setError('Unable to reach backend. Please try again.');
      setSignResults([]);
    } finally {
      setIsLoading(false);
    }
  }, []);

  // =============================================================================
  // SPEECH RECOGNITION - Uses Web Speech API for Hindi STT (Google-powered)
  // For English, falls back to Whisper via backend
  // =============================================================================

  const startListening = useCallback(async () => {
    setIsListening(true);
    setTranscription('');
    setCurrentSign(undefined);
    setCurrentImageUrl(undefined);
    setGloss(undefined);
    setSignResults([]);
    setCaptions(null);
    setError(null);

    // For Hindi: Use Web Speech API (Google-powered, better for Hindi)
    if (inputLanguage === 'hi') {
      const SpeechRecognitionAPI = window.SpeechRecognition || window.webkitSpeechRecognition;
      
      if (!SpeechRecognitionAPI) {
        setError('Speech recognition not supported. Please use Chrome or Edge.');
        setIsListening(false);
        return;
      }

      const recognition = new SpeechRecognitionAPI();
      recognition.lang = 'hi-IN'; // Hindi (India)
      recognition.continuous = false;
      recognition.interimResults = true;

      recognition.onresult = async (event) => {
        const transcript = event.results[0][0].transcript;
        setTranscription(transcript);
        
        // Only process final result
        if (event.results[0].isFinal) {
          setIsListening(false);
          // Send Hindi text to backend for processing
          fetchFromBackend(transcript);
        }
      };

      recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setError(`Speech recognition error: ${event.error}`);
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recognition;
      recognition.start();
      return;
    }

    // For English: Use Whisper via backend (better accuracy)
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
  }, [inputLanguage, fetchAudioFromBackend, fetchFromBackend]);

  const stopListening = useCallback(() => {
    // Stop Web Speech API recognition (for Hindi)
    if (recognitionRef.current) {
      recognitionRef.current.stop();
      recognitionRef.current = null;
    }
    
    // Stop MediaRecorder (for English/Whisper)
    const recorder = mediaRecorderRef.current;
    if (recorder && recorder.state !== 'inactive') {
      recorder.stop();
    } else {
      setIsListening(false);
    }
  }, []);

  // Cycle through signs
  useEffect(() => {
    const active = signResults.length > 0 ? signResults : glossArray.map(g => ({ gloss: g, image_url: undefined, exists: false }));

    if (active.length > 0 && signIndex < active.length) {
      const item = active[signIndex];
      setCurrentSign(item.gloss);
      setCurrentImageUrl(item.image_url ? `${API_BASE}${item.image_url}` : undefined);
      const timer = setTimeout(() => {
        setSignIndex(prev => prev + 1);
      }, 1500);
      return () => clearTimeout(timer);
    }
  }, [glossArray, signIndex, signResults]);

  return (
    <div className="min-h-screen flex flex-col bg-background">
      {/* Skip link */}
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      {/* Header - Clean and polished */}
      <header className="w-full py-5 px-4 lg:px-8 border-b border-border bg-card/50">
        <div className="w-full flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Button 
              variant="ghost" 
              size="icon" 
              onClick={() => navigate('/')}
              aria-label="Go back home"
              className="hover:bg-primary/10"
            >
              <ArrowLeft className="w-5 h-5" />
            </Button>
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-primary rounded-xl flex items-center justify-center shadow-soft">
                <Hand className="w-6 h-6 text-primary-foreground" />
              </div>
              <span className="text-xl font-bold text-foreground tracking-tight">SCRIBE</span>
            </div>
          </div>
          
          <LanguageToggle />
        </div>
      </header>

      {/* Main content */}
      <main id="main-content" className="flex-1 flex flex-col lg:flex-row">
        {/* Sign Display Area - 60% */}
        <div className="flex-1 lg:w-[60%] p-8 lg:p-10 flex items-center justify-center bg-gradient-to-br from-primary/5 via-background to-accent/10">
          <div className="w-full h-full animate-fade-in">
            <SignDisplay currentSign={currentSign} gloss={gloss} imageUrl={currentImageUrl} />
          </div>
        </div>

        {/* Controls Area - 40% */}
        <div className="lg:w-[40%] p-6 lg:p-8 flex flex-col gap-6 border-t lg:border-t-0 lg:border-l border-border bg-card/30 overflow-auto">
          {/* Input Language Selector */}
          <div className="input-lang-selector">
            <span className="text-body-md font-semibold text-foreground">Speak in:</span>
            <div className="flex gap-2">
              <Button
                variant={inputLanguage === 'hi' ? 'default' : 'outline'}
                size="sm"
                onClick={() => setInputLanguage('hi')}
                className="min-w-[90px]"
              >
                in Hindi
              </Button>
              <Button
                variant={inputLanguage === 'en' ? 'default' : 'outline'}
                size="sm"
                onClick={() => setInputLanguage('en')}
                className="min-w-[90px]"
              >
                en English
              </Button>
            </div>
          </div>

          <TranscriptionCard text={transcription} isListening={isListening} />
          
          <TranscriptionControls
            isListening={isListening}
            onStartListening={startListening}
            onStopListening={stopListening}
          />

          {captions && (
            <div className="captions-display">
              {/* Show Hindi caption if available */}
              {captions.hindi && (
                <div className="space-y-1">
                  <span className="inline-flex items-center px-3 py-1 rounded-lg bg-primary/10 text-primary text-body-sm font-semibold">
                    हिंदी (Hindi)
                  </span>
                  <p className="text-body-lg text-foreground font-medium">{captions.hindi}</p>
                </div>
              )}
              
              {/* Show English caption if available */}
              {captions.english && (
                <div className="space-y-1">
                  <span className="inline-flex items-center px-3 py-1 rounded-lg bg-accent text-accent-foreground text-body-sm font-semibold">
                    English
                  </span>
                  <p className="text-body-lg text-foreground font-medium">{captions.english}</p>
                </div>
              )}
              
              {/* Fallback to original/translated if new fields not available */}
              {!captions.hindi && !captions.english && (
                <div className="space-y-3">
                  <p className="text-body-lg text-foreground"><strong>Original:</strong> {captions.original}</p>
                  <p className="text-body-lg text-foreground"><strong>Translated:</strong> {captions.translated}</p>
                </div>
              )}
            </div>
          )}

          {error && (
            <div className="p-4 rounded-xl bg-destructive/10 text-destructive text-body-md border-2 border-destructive/30">
              {error}
            </div>
          )}

          {isLoading && (
            <div className="flex items-center gap-3 text-muted-foreground text-body-md">
              <div className="w-5 h-5 border-2 border-primary/30 border-t-primary rounded-full animate-spin" />
              <span className="font-medium">Fetching signs...</span>
            </div>
          )}

          {/* Speak For Me Link - Calm variant for non-emergency */}
          <Button
            variant="calm"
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
