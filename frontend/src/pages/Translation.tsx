import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Hand, ArrowLeft, Volume2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { SignDisplay } from '@/components/SignDisplay';
import { TranscriptionCard } from '@/components/TranscriptionCard';
import { TranscriptionControls } from '@/components/TranscriptionControls';
import { LanguageToggle } from '@/components/LanguageToggle';
import { useLanguage } from '@/contexts/LanguageContext';

// Mock sentences for demo
const mockSentences = [
  "Hello, how can I help you today?",
  "Thank you for your patience.",
  "Please wait here for a moment.",
  "Can you write that down for me?",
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
  const [gloss, setGloss] = useState<string | undefined>();
  const [signIndex, setSignIndex] = useState(0);
  const [glossArray, setGlossArray] = useState<string[]>([]);

  // Simulate speech recognition
  const startListening = useCallback(() => {
    setIsListening(true);
    setTranscription('');
    setCurrentSign(undefined);
    setGloss(undefined);
    
    // Simulate receiving transcription
    const randomSentence = mockSentences[Math.floor(Math.random() * mockSentences.length)];
    let charIndex = 0;
    
    const typeInterval = setInterval(() => {
      if (charIndex < randomSentence.length) {
        setTranscription(randomSentence.substring(0, charIndex + 1));
        charIndex++;
      } else {
        clearInterval(typeInterval);
        // Convert to gloss and start showing signs
        const glossResult = textToGloss(randomSentence);
        setGlossArray(glossResult);
        setGloss(glossResult.join(' '));
        setSignIndex(0);
      }
    }, 50);

    return () => clearInterval(typeInterval);
  }, []);

  const stopListening = useCallback(() => {
    setIsListening(false);
  }, []);

  // Cycle through signs
  useEffect(() => {
    if (glossArray.length > 0 && signIndex < glossArray.length) {
      setCurrentSign(glossArray[signIndex]);
      const timer = setTimeout(() => {
        setSignIndex(prev => prev + 1);
      }, 1500);
      return () => clearTimeout(timer);
    }
  }, [glossArray, signIndex]);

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
            <SignDisplay currentSign={currentSign} gloss={gloss} />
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
