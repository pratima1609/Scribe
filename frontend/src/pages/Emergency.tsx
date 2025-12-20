import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Hand, Heart, Shield, MessageCircle, X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { SignDisplay } from '@/components/SignDisplay';
import { LanguageToggle } from '@/components/LanguageToggle';
import { useLanguage } from '@/contexts/LanguageContext';

interface EmergencyPhrase {
  key: string;
  sign: string;
  gloss: string;
}

const emergencyCategories: Record<string, { icon: React.ReactNode; colorClass: string; phrases: EmergencyPhrase[] }> = {
  medical: {
    icon: <Heart className="w-6 h-6" />,
    colorClass: 'border-destructive/30 hover:border-destructive hover:bg-destructive/5',
    phrases: [
      { key: 'phrase.needHelp', sign: 'HELP', gloss: 'HELP NEED' },
      { key: 'phrase.callAmbulance', sign: 'AMBULANCE', gloss: 'AMBULANCE CALL' },
      { key: 'phrase.nearestHospital', sign: 'HOSPITAL', gloss: 'HOSPITAL NEAR WHERE' },
    ],
  },
  safety: {
    icon: <Shield className="w-6 h-6" />,
    colorClass: 'border-warning/30 hover:border-warning hover:bg-warning/5',
    phrases: [
      { key: 'phrase.inDanger', sign: 'DANGER', gloss: 'DANGER I' },
      { key: 'phrase.callPolice', sign: 'POLICE', gloss: 'POLICE CALL' },
    ],
  },
  communication: {
    icon: <MessageCircle className="w-6 h-6" />,
    colorClass: 'border-primary/30 hover:border-primary hover:bg-primary/5',
    phrases: [
      { key: 'phrase.iAmDeaf', sign: 'DEAF', gloss: 'DEAF I' },
      { key: 'phrase.speakSlowly', sign: 'SLOW', gloss: 'SLOW SPEAK PLEASE' },
      { key: 'phrase.writeItDown', sign: 'WRITE', gloss: 'WRITE PLEASE' },
    ],
  },
};

export default function Emergency() {
  const navigate = useNavigate();
  const { t } = useLanguage();
  const [selectedPhrase, setSelectedPhrase] = useState<EmergencyPhrase | null>(null);

  const handlePhraseClick = (phrase: EmergencyPhrase) => {
    setSelectedPhrase(phrase);
  };

  const clearSelection = () => {
    setSelectedPhrase(null);
  };

  return (
    <div className="min-h-screen flex flex-col bg-background">
      {/* Skip link */}
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      {/* Header */}
      <header className="w-full py-4 px-4 lg:px-6 border-b border-border bg-destructive/5">
        <div className="container flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button 
              variant="ghost" 
              size="icon" 
              onClick={() => navigate('/translate')}
              aria-label={t('emergency.back')}
            >
              <ArrowLeft className="w-5 h-5" />
            </Button>
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-destructive rounded-lg flex items-center justify-center">
                <Hand className="w-5 h-5 text-destructive-foreground" />
              </div>
              <span className="text-lg font-bold text-foreground">SCRIBE</span>
            </div>
          </div>
          
          <LanguageToggle />
        </div>
      </header>

      {/* Main content */}
      <main id="main-content" className="flex-1 flex flex-col lg:flex-row">
        {/* Sign Display - shows when phrase is selected */}
        {selectedPhrase && (
          <div className="lg:w-[50%] p-4 lg:p-8 flex flex-col bg-muted/30 animate-fade-in">
            <div className="flex justify-end mb-4">
              <Button
                variant="ghost"
                size="icon"
                onClick={clearSelection}
                aria-label="Close sign display"
              >
                <X className="w-5 h-5" />
              </Button>
            </div>
            <div className="flex-1 flex items-center justify-center">
              <SignDisplay currentSign={selectedPhrase.sign} gloss={selectedPhrase.gloss} />
            </div>
            <div className="mt-4 p-4 bg-card rounded-xl text-center">
              <p className="text-display-md text-foreground font-semibold">
                {t(selectedPhrase.key)}
              </p>
            </div>
          </div>
        )}

        {/* Phrase Selection */}
        <div className={`${selectedPhrase ? 'lg:w-[50%]' : 'w-full'} p-4 lg:p-8 overflow-auto`}>
          <div className="container max-w-2xl mx-auto">
            {/* Title */}
            <div className="mb-8 text-center lg:text-left">
              <h1 className="text-display-md text-foreground mb-2 flex items-center justify-center lg:justify-start gap-3">
                <span className="text-2xl">🚨</span>
                {t('emergency.title')}
              </h1>
              <p className="text-body-md text-muted-foreground">
                {t('emergency.subtitle')}
              </p>
            </div>

            {/* Categories */}
            <div className="space-y-8">
              {Object.entries(emergencyCategories).map(([categoryKey, category]) => (
                <section key={categoryKey} aria-labelledby={`${categoryKey}-heading`}>
                  <h2 
                    id={`${categoryKey}-heading`}
                    className="text-body-lg font-semibold text-foreground mb-4 flex items-center gap-2"
                  >
                    {category.icon}
                    {t(`emergency.${categoryKey}`)}
                  </h2>
                  <div className="grid gap-3">
                    {category.phrases.map((phrase) => (
                      <button
                        key={phrase.key}
                        onClick={() => handlePhraseClick(phrase)}
                        className={`emergency-card text-left ${category.colorClass} ${
                          selectedPhrase?.key === phrase.key ? 'ring-2 ring-primary' : ''
                        }`}
                        aria-pressed={selectedPhrase?.key === phrase.key}
                      >
                        <p className="text-body-lg font-medium text-foreground">
                          {t(phrase.key)}
                        </p>
                      </button>
                    ))}
                  </div>
                </section>
              ))}
            </div>

            {/* Back button */}
            <div className="mt-8">
              <Button
                variant="outline"
                size="lg"
                onClick={() => navigate('/translate')}
                className="w-full lg:w-auto"
              >
                <ArrowLeft className="w-5 h-5" />
                {t('emergency.back')}
              </Button>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
