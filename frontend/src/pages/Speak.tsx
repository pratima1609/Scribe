import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Hand, ArrowLeft, Volume2, Heart, Shield, MessageCircle, Send, Mic } from 'lucide-react';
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

const categories: Record<string, { icon: React.ReactNode; colorClass: string; bgClass: string; phrases: Phrase[] }> = {
  communication: {
    icon: <MessageCircle className="w-5 h-5" />,
    colorClass: 'border-primary/30 hover:border-primary/60 hover:bg-primary/5',
    bgClass: 'bg-primary/5',
    phrases: [
      { key: 'phrase.iAmDeaf', sign: 'DEAF', gloss: 'DEAF I' },
      { key: 'phrase.speakSlowly', sign: 'SLOW', gloss: 'SLOW SPEAK PLEASE' },
      { key: 'phrase.writeItDown', sign: 'WRITE', gloss: 'WRITE PLEASE' },
    ],
  },
  medical: {
    icon: <Heart className="w-5 h-5" />,
    colorClass: 'border-destructive/30 hover:border-destructive/60 hover:bg-destructive/5',
    bgClass: 'bg-destructive/5',
    phrases: [
      { key: 'phrase.needHelp', sign: 'HELP', gloss: 'HELP NEED' },
      { key: 'phrase.callAmbulance', sign: 'AMBULANCE', gloss: 'AMBULANCE CALL' },
      { key: 'phrase.nearestHospital', sign: 'HOSPITAL', gloss: 'HOSPITAL NEAR WHERE' },
    ],
  },
  safety: {
    icon: <Shield className="w-5 h-5" />,
    colorClass: 'border-warning/30 hover:border-warning/60 hover:bg-warning/5',
    bgClass: 'bg-warning/5',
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

      {/* Header - Compact and clean */}
      <header className="w-full py-4 px-4 lg:px-8 border-b border-border bg-card/50 shrink-0">
        <div className="w-full flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Button 
              variant="ghost" 
              size="icon" 
              onClick={() => navigate('/translate')}
              aria-label={t('speakForMe.back')}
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

      {/* Main content - Priority: Spoken text > Quick phrases > Custom input */}
      <main id="main-content" className="flex-1 flex flex-col lg:flex-row overflow-hidden">
        
        {/* LEFT: Spoken Text Display - PRIORITY AREA (55%) */}
        <div className="lg:w-[55%] p-6 lg:p-10 flex flex-col bg-gradient-to-br from-primary/5 via-background to-accent/10 shrink-0">
          <div className="flex-1 flex items-center justify-center">
            {spokenText ? (
              <div className="spoken-text-display w-full max-w-lg text-center animate-fade-in">
                {/* Speaking indicator */}
                <div className="flex items-center justify-center gap-3 mb-6">
                  <div className={`relative ${isSpeaking ? 'animate-gentle-pulse' : ''}`}>
                    <Volume2 className={`w-8 h-8 text-primary ${isSpeaking ? 'text-success' : ''}`} />
                    {isSpeaking && (
                      <span className="absolute -top-1 -right-1 flex h-3 w-3">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-success opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-3 w-3 bg-success"></span>
                      </span>
                    )}
                  </div>
                  <span className="text-body-lg text-muted-foreground font-semibold">
                    {isSpeaking ? t('speakForMe.speaking') : t('speakForMe.lastSpoken')}
                  </span>
                </div>
                
                {/* Main spoken text - HIGH VISIBILITY */}
                <p className="text-display-lg lg:text-display-xl text-foreground font-bold leading-tight tracking-tight">
                  {spokenText}
                </p>
              </div>
            ) : (
              <div className="text-center text-muted-foreground p-8">
                <div className="w-24 h-24 mx-auto mb-6 rounded-full bg-muted/50 flex items-center justify-center">
                  <Mic className="w-12 h-12 opacity-40" />
                </div>
                <p className="text-body-xl font-medium">{t('speakForMe.subtitle')}</p>
                <p className="text-body-md mt-2 opacity-70">Select a phrase or type your message</p>
              </div>
            )}
          </div>
        </div>

        {/* RIGHT: Controls Panel (45%) */}
        <div className="flex-1 lg:w-[45%] p-5 lg:p-8 flex flex-col gap-5 border-t lg:border-t-0 lg:border-l border-border bg-card/30 overflow-auto">
          
          {/* Section Title */}
          <div className="shrink-0">
            <h1 className="text-display-sm text-foreground flex items-center gap-3">
              <div className="w-10 h-10 bg-primary/10 rounded-xl flex items-center justify-center">
                <Volume2 className="w-5 h-5 text-primary" />
              </div>
              {t('speakForMe.title')}
            </h1>
          </div>

          {/* Quick Phrases Section - EMPHASIZED */}
          <div className="flex-1 flex flex-col gap-4">
            {/* Category Selector */}
            <div className="flex items-center gap-4">
              <label className="text-body-md font-semibold text-foreground shrink-0">
                {t('speakForMe.selectCategory')}
              </label>
              <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                <SelectTrigger className="flex-1 bg-background border-2 hover:border-primary/40 transition-all duration-250">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-popover border-2">
                  <SelectItem value="communication">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center">
                        <MessageCircle className="w-4 h-4 text-primary" />
                      </div>
                      <span className="font-medium">{t('emergency.communication')}</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="medical">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-lg bg-destructive/10 flex items-center justify-center">
                        <Heart className="w-4 h-4 text-destructive" />
                      </div>
                      <span className="font-medium">{t('emergency.medical')}</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="safety">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-lg bg-warning/10 flex items-center justify-center">
                        <Shield className="w-4 h-4 text-warning" />
                      </div>
                      <span className="font-medium">{t('emergency.safety')}</span>
                    </div>
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Quick Phrase Buttons - Large touch targets */}
            <div className="flex-1">
              <label className="text-body-sm font-semibold text-muted-foreground mb-3 block uppercase tracking-wider">
                {t('speakForMe.quickPhrases')}
              </label>
              <div className="grid grid-cols-1 gap-3">
                {currentPhrases.map((phrase) => (
                  <button
                    key={phrase.key}
                    onClick={() => handlePhraseClick(phrase)}
                    disabled={isSpeaking}
                    className={`
                      phrase-btn flex items-center justify-between
                      ${currentCategory.colorClass}
                      ${selectedPhrase?.key === phrase.key ? 'phrase-btn-selected' : ''}
                      disabled:opacity-50 disabled:cursor-not-allowed
                    `}
                  >
                    <span className="text-foreground text-body-lg">{t(phrase.key)}</span>
                    <div className={`
                      w-10 h-10 rounded-lg flex items-center justify-center
                      ${selectedPhrase?.key === phrase.key ? 'bg-primary/20' : 'bg-muted/50'}
                      transition-all duration-250
                    `}>
                      <Volume2 className={`w-5 h-5 ${
                        isSpeaking && selectedPhrase?.key === phrase.key 
                          ? 'text-success animate-pulse' 
                          : 'text-muted-foreground'
                      }`} />
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {/* Custom Text Input - DE-EMPHASIZED (smaller, less prominent) */}
            <div className="custom-input-area shrink-0">
              <label className="text-body-sm font-medium text-muted-foreground mb-2 flex items-center gap-2">
                <MessageCircle className="w-4 h-4" />
                {t('speakForMe.customLabel')}
              </label>
              <div className="flex gap-3">
                <Textarea
                  value={customText}
                  onChange={(e) => setCustomText(e.target.value)}
                  placeholder={t('speakForMe.customPlaceholder')}
                  className="flex-1 bg-background resize-none text-body-md border border-border/60 focus:border-primary/50 focus:ring-1 focus:ring-primary/20 rounded-xl min-h-[60px] max-h-[80px]"
                  maxLength={200}
                />
                <Button
                  onClick={handleCustomSpeak}
                  disabled={!customText.trim() || isSpeaking}
                  size="lg"
                  className="shrink-0 px-6"
                >
                  <Send className="w-5 h-5" />
                </Button>
              </div>
            </div>
          </div>

          {/* Back button */}
          <div className="shrink-0 pt-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => navigate('/translate')}
              className="text-muted-foreground hover:text-foreground"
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
