import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { LanguageToggle } from '@/components/LanguageToggle';
import { useLanguage } from '@/contexts/LanguageContext';
import { Hand, ArrowRight, Globe, MessageCircle, AlertTriangle } from 'lucide-react';

export default function Landing() {
  const navigate = useNavigate();
  const { t } = useLanguage();

  return (
    <div className="relative min-h-screen flex flex-col overflow-hidden bg-background">
      {/* Decorative gradient blobs */}
      <div className="absolute top-1/2 -right-32 w-96 h-96 bg-accent/30 rounded-full blur-3xl" />

      {/* Skip link */}
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>

      {/* Header */}
      <header className="relative z-10 w-full py-6 px-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary rounded-xl flex items-center justify-center shadow-md">
              <Hand className="w-6 h-6 text-primary-foreground" />
            </div>
            <span className="text-xl font-bold tracking-wide">SCRIBE</span>
          </div>
          <LanguageToggle />
        </div>
      </header>

      {/* Main */}
      <main
        id="main-content"
        className="relative z-10 flex-1 flex items-center justify-center px-6 py-16"
      >
        <div className="max-w-3xl text-center">
          {/* Floating icon */}
          <div className="mb-10 flex justify-center">
            <div className="w-28 h-28 rounded-3xl bg-accent flex items-center justify-center animate-float-soft shadow-lg shadow-primary/30 ring-4 ring-primary/10">
              <Hand className="w-14 h-14 text-primary" strokeWidth={1.5} />
            </div>
          </div>

          {/* Headline */}
          <h1 className="text-display-xl mb-6 leading-tight animate-fade-in">
            {t('landing.headline')}
          </h1>

          {/* Subtext */}
          <p className="text-body-lg text-muted-foreground mb-12 max-w-2xl mx-auto animate-fade-in delay-100">
            {t('landing.subtext')}
          </p>

          {/* CTA */}
          <div className="animate-fade-in delay-200">
            <Button
              onClick={() => navigate('/translate')}
              size="xl"
              className="group relative overflow-hidden"
              aria-label={t('landing.cta')}
            >
              <span className="relative z-10 flex items-center gap-2">
                {t('landing.cta')}
                <ArrowRight className="w-5 h-5 transition-transform group-hover:translate-x-1" />
              </span>
              <span className="absolute inset-0 bg-primary/20 opacity-0 group-hover:opacity-100 transition-opacity" />
            </Button>
          </div>

          {/* Value props */}
          <div className="mt-20 grid grid-cols-1 sm:grid-cols-3 gap-6 animate-fade-in delay-300">
            <Feature
              icon={<Globe />}
              title="Multilingual"
              desc="English & Hindi support"
            />
            <Feature
              icon={<MessageCircle />}
              title="ISL Focused"
              desc="Designed for Indian Sign Language"
            />
            <Feature
              icon={<AlertTriangle />}
              title="Emergency Ready"
              desc="Quick access to critical phrases"
            />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="relative z-10 py-6 px-6 text-center text-muted-foreground text-body-sm">
        Built with accessibility and inclusion at its core
      </footer>
    </div>
  );
}

/* Feature Card */
function Feature({
  icon,
  title,
  desc,
}: {
  icon: React.ReactNode;
  title: string;
  desc: string;
}) {
  return (
    <div className="rounded-2xl border bg-background/70 backdrop-blur p-6 text-center shadow-sm hover:shadow-md transition-shadow hover-lift">
      <div className="mx-auto mb-4 w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center text-primary">
        {icon}
      </div>
      <h3 className="font-semibold mb-1">{title}</h3>
      <p className="text-body-sm text-muted-foreground">{desc}</p>
    </div>
  );
}
