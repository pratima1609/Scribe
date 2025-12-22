import { useState, useEffect, useCallback, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Hand, ArrowLeft, Volume2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { SignDisplay } from '@/components/SignDisplay';
import { TranscriptionCard } from '@/components/TranscriptionCard';
import { TranscriptionControls } from '@/components/TranscriptionControls';
import { LanguageToggle } from '@/components/LanguageToggle';
import { useLanguage } from '@/contexts/LanguageContext';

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
  captions: { original: string; translated: string };
  gloss: string[];
  signs: ApiSign[];
};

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
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);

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
            </div>
          </div>
          
          <LanguageToggle />
        </div>
      </header>

      {/* Main content */}
      <main id="main-content" className="flex-1 flex flex-col lg:flex-row">
        {/* Sign Display Area - 60% */}
        <div className="flex-1 lg:w-[60%] p-4 lg:p-8 flex items-center justify-center bg-muted/30">
          <div className="w-full max-w-xl">
            <SignDisplay currentSign={currentSign} gloss={gloss} imageUrl={currentImageUrl} />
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

          {captions && (
            <div className="p-4 border border-border rounded-xl bg-background">
              <p className="text-body-md text-foreground"><strong>Original:</strong> {captions.original}</p>
              <p className="text-body-md text-foreground mt-2"><strong>Translated:</strong> {captions.translated}</p>
            </div>
          )}

          {error && (
            <div className="p-3 rounded-lg bg-destructive/10 text-destructive text-body-sm border border-destructive/30">
              {error}
            </div>
          )}

          {isLoading && (
            <p className="text-muted-foreground text-body-sm">Fetching signs...</p>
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
