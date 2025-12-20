import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { LanguageToggle } from '@/components/LanguageToggle';
import { useLanguage } from '@/contexts/LanguageContext';
import { Hand, ArrowRight } from 'lucide-react';

export default function Landing() {
  const navigate = useNavigate();
  const { t } = useLanguage();

  return (
    <div className="min-h-screen flex flex-col bg-background">
      {/* Skip link for accessibility */}
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      {/* Header */}
      <header className="w-full py-6 px-6">
        <div className="container flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary rounded-xl flex items-center justify-center">
              <Hand className="w-6 h-6 text-primary-foreground" />
            </div>
            <span className="text-xl font-bold text-foreground">SCRIBE</span>
          </div>
          <LanguageToggle />
        </div>
      </header>

      {/* Main content */}
      <main id="main-content" className="flex-1 flex items-center justify-center px-6 py-12">
        <div className="container max-w-2xl text-center">
          {/* Icon */}
          <div className="mb-8 animate-fade-in">
            <div className="w-24 h-24 bg-accent rounded-3xl flex items-center justify-center mx-auto">
              <Hand className="w-12 h-12 text-primary" strokeWidth={1.5} />
            </div>
          </div>

          {/* Headline */}
          <h1 className="text-display-xl text-foreground mb-6 animate-fade-in" style={{ animationDelay: '0.1s' }}>
            {t('landing.headline')}
          </h1>

          {/* Subtext */}
          <p className="text-body-lg text-muted-foreground mb-12 max-w-xl mx-auto animate-fade-in" style={{ animationDelay: '0.2s' }}>
            {t('landing.subtext')}
          </p>

          {/* CTA Button */}
          <div className="animate-fade-in" style={{ animationDelay: '0.3s' }}>
            <Button
              onClick={() => navigate('/translate')}
              size="xl"
              className="group"
              aria-label={t('landing.cta')}
            >
              {t('landing.cta')}
              <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </Button>
          </div>

          {/* Features hint */}
          <div className="mt-16 flex flex-wrap justify-center gap-6 text-muted-foreground animate-fade-in" style={{ animationDelay: '0.4s' }}>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-primary" />
              <span className="text-body-sm">English & Hindi</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-primary" />
              <span className="text-body-sm">Indian Sign Language</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-primary" />
              <span className="text-body-sm">Emergency Phrases</span>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="py-6 px-6 text-center text-muted-foreground text-body-sm">
        <p>Built with accessibility in mind for the deaf community</p>
      </footer>
    </div>
  );
}
