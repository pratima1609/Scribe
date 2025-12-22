import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Hand, ArrowLeft, Volume2, Heart, Shield, MessageCircle, Send } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { LanguageToggle } from '@/components/LanguageToggle';
import { useLanguage } from '@/contexts/LanguageContext';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Textarea } from '@/components/ui/textarea';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

interface Phrase {
  key: string;
  sign: string;
  gloss: string;
}

const categories: Record<string, { icon: React.ReactNode; colorClass: string; phrases: Phrase[] }> = {
  communication: {
    icon: <MessageCircle className="w-5 h-5" />,
    colorClass: 'border-primary/30 hover:border-primary hover:bg-primary/5',
    phrases: [
      { key: 'phrase.iAmDeaf', sign: 'DEAF', gloss: 'DEAF I' },
      { key: 'phrase.speakSlowly', sign: 'SLOW', gloss: 'SLOW SPEAK PLEASE' },
      { key: 'phrase.writeItDown', sign: 'WRITE', gloss: 'WRITE PLEASE' },
    ],
  },
  medical: {
    icon: <Heart className="w-5 h-5" />,
    colorClass: 'border-destructive/30 hover:border-destructive hover:bg-destructive/5',
    phrases: [
      { key: 'phrase.needHelp', sign: 'HELP', gloss: 'HELP NEED' },
      { key: 'phrase.callAmbulance', sign: 'AMBULANCE', gloss: 'AMBULANCE CALL' },
      { key: 'phrase.nearestHospital', sign: 'HOSPITAL', gloss: 'HOSPITAL NEAR WHERE' },
    ],
  },
  safety: {
    icon: <Shield className="w-5 h-5" />,
    colorClass: 'border-warning/30 hover:border-warning hover:bg-warning/5',
    phrases: [
      { key: 'phrase.inDanger', sign: 'DANGER', gloss: 'DANGER I' },
      { key: 'phrase.callPolice', sign: 'POLICE', gloss: 'POLICE CALL' },
    ],
  },
};

export default function Speak() {
  const navigate = useNavigate();
  const { t, language } = useLanguage();
  const [selectedCategory, setSelectedCategory] = useState<string>('communication');
  const [customText, setCustomText] = useState('');
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [selectedPhrase, setSelectedPhrase] = useState<Phrase | null>(null);
  const [spokenText, setSpokenText] = useState<string>('');

  const speakText = async (text: string, phrase?: Phrase) => {
    const form = new FormData();
    form.append('text', text);
    form.append('lang', language);

    const playWithSynth = () => {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = language === 'hi' ? 'hi-IN' : 'en-US';
        utterance.rate = 0.9;
        utterance.onstart = () => setIsSpeaking(true);
        utterance.onend = () => setIsSpeaking(false);
        utterance.onerror = () => setIsSpeaking(false);
        window.speechSynthesis.speak(utterance);
        setSpokenText(text);
        if (phrase) setSelectedPhrase(phrase);
        return true;
      }
      return false;
    };

    try {
      const res = await fetch(`${API_BASE}/api/tts`, {
        method: 'POST',
        body: form,
      });

      if (!res.ok) {
        throw new Error('tts-failed');
      }

      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audio.onplaying = () => setIsSpeaking(true);
      audio.onended = () => {
        setIsSpeaking(false);
        URL.revokeObjectURL(url);
      };
      audio.onerror = () => {
        setIsSpeaking(false);
        URL.revokeObjectURL(url);
      };
      setSpokenText(text);
      if (phrase) setSelectedPhrase(phrase);
      await audio.play();
    } catch (_) {
      // Fallback to browser TTS
      if (!playWithSynth()) {
        setIsSpeaking(false);
      }
    }
  };

  const handlePhraseClick = (phrase: Phrase) => {
    const text = t(phrase.key);
    speakText(text, phrase);
  };

  const handleCustomSpeak = () => {
    if (customText.trim()) {
      speakText(customText.trim());
      setSelectedPhrase(null);
    }
  };

  const currentCategory = categories[selectedCategory];
  const currentPhrases = currentCategory?.phrases || [];

  return (
    <div className="h-screen flex flex-col bg-background overflow-hidden">
      {/* Skip link */}
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      {/* Header */}
      <header className="w-full py-3 px-4 lg:px-6 border-b border-border bg-primary/5 shrink-0">
        <div className="container flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button 
              variant="ghost" 
              size="icon" 
              onClick={() => navigate('/translate')}
              aria-label={t('speakForMe.back')}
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

      {/* Main content - Single frame, no scroll */}
      <main id="main-content" className="flex-1 flex flex-col lg:flex-row overflow-hidden">
        {/* Left Panel - Spoken text display */}
        <div className="lg:w-[45%] p-4 lg:p-6 flex flex-col bg-muted/30 shrink-0">
          <div className="flex-1 flex items-center justify-center">
            {spokenText ? (
              <div className="w-full max-w-md p-6 bg-card rounded-2xl text-center border-2 border-primary/20 shadow-lg animate-fade-in">
                <div className="flex items-center justify-center gap-2 mb-4">
                  <Volume2 className={`w-6 h-6 text-primary ${isSpeaking ? 'animate-pulse' : ''}`} />
                  <span className="text-body-md text-muted-foreground font-medium">
                    {isSpeaking ? t('speakForMe.speaking') : t('speakForMe.lastSpoken')}
                  </span>
                </div>
                <p className="text-display-lg text-foreground font-bold leading-tight">
                  {spokenText}
                </p>
              </div>
            ) : (
              <div className="text-center text-muted-foreground">
                <Volume2 className="w-16 h-16 mx-auto mb-4 opacity-30" />
                <p className="text-body-lg">{t('speakForMe.subtitle')}</p>
              </div>
            )}
          </div>
        </div>

        {/* Right Panel - Controls */}
        <div className="flex-1 lg:w-[55%] p-4 lg:p-6 flex flex-col gap-4 border-t lg:border-t-0 lg:border-l border-border">
          {/* Title */}
          <div className="shrink-0">
            <h1 className="text-display-sm text-foreground mb-1 flex items-center gap-2">
              <Volume2 className="w-6 h-6 text-primary" />
              {t('speakForMe.title')}
            </h1>
          </div>

          {/* Category & Quick Phrases - Compact */}
          <div className="flex gap-4 shrink-0">
            <div className="w-1/3">
              <label className="text-body-sm font-medium text-foreground mb-1 block">
                {t('speakForMe.selectCategory')}
              </label>
              <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                <SelectTrigger className="w-full bg-background">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-popover">
                  <SelectItem value="communication">
                    <div className="flex items-center gap-2">
                      <MessageCircle className="w-4 h-4" />
                      {t('emergency.communication')}
                    </div>
                  </SelectItem>
                  <SelectItem value="medical">
                    <div className="flex items-center gap-2">
                      <Heart className="w-4 h-4" />
                      {t('emergency.medical')}
                    </div>
                  </SelectItem>
                  <SelectItem value="safety">
                    <div className="flex items-center gap-2">
                      <Shield className="w-4 h-4" />
                      {t('emergency.safety')}
                    </div>
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="flex-1">
              <label className="text-body-sm font-medium text-foreground mb-1 block">
                {t('speakForMe.quickPhrases')}
              </label>
              <div className="flex flex-wrap gap-2">
                {currentPhrases.map((phrase) => (
                  <button
                    key={phrase.key}
                    onClick={() => handlePhraseClick(phrase)}
                    disabled={isSpeaking}
                    className={`px-3 py-2 rounded-lg border-2 transition-all disabled:opacity-50 flex items-center gap-2 text-body-sm font-medium ${currentCategory.colorClass} ${
                      selectedPhrase?.key === phrase.key ? 'ring-2 ring-primary bg-primary/10' : ''
                    }`}
                  >
                    <span className="text-foreground">{t(phrase.key)}</span>
                    <Volume2 className={`w-4 h-4 text-muted-foreground ${
                      isSpeaking && selectedPhrase?.key === phrase.key ? 'animate-pulse text-primary' : ''
                    }`} />
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Custom Text Input - HIGHLIGHTED */}
          <div className="flex-1 flex flex-col gap-3 p-4 rounded-2xl border-2 border-primary bg-primary/5 shadow-[0_0_20px_hsl(var(--primary)/0.15)]">
            <label className="text-body-md font-semibold text-foreground flex items-center gap-2">
              <MessageCircle className="w-5 h-5 text-primary" />
              {t('speakForMe.customLabel')}
            </label>
            <Textarea
              value={customText}
              onChange={(e) => setCustomText(e.target.value)}
              placeholder={t('speakForMe.customPlaceholder')}
              className="flex-1 bg-background resize-none text-body-lg border-2 border-primary/30 focus:border-primary focus:ring-2 focus:ring-primary/20 rounded-xl"
              maxLength={300}
            />
            <Button
              onClick={handleCustomSpeak}
              disabled={!customText.trim() || isSpeaking}
              className="w-full"
              size="lg"
            >
              <Send className="w-5 h-5" />
              {isSpeaking ? t('speakForMe.speaking') : t('speakForMe.speakNow')}
            </Button>
          </div>

          {/* Back button - Compact */}
          <div className="shrink-0">
            <Button
              variant="outline"
              size="default"
              onClick={() => navigate('/translate')}
            >
              <ArrowLeft className="w-4 h-4" />
              {t('speakForMe.back')}
            </Button>
          </div>
        </div>
      </main>
    </div>
  );
}
