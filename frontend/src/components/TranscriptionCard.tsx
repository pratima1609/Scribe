import { useLanguage } from '@/contexts/LanguageContext';

interface TranscriptionCardProps {
  text: string;
  isListening: boolean;
}

export function TranscriptionCard({ text, isListening }: TranscriptionCardProps) {
  const { t, language } = useLanguage();

  return (
    <div className="transcription-card hover-lift">
      <div className="flex items-center justify-between mb-5">
        <h2 className="text-body-xl font-bold text-foreground">
          {t('translation.liveTranscription')}
        </h2>
        <div className={`status-indicator ${isListening ? 'status-indicator-listening' : 'status-indicator-idle'}`}>
          {isListening && (
            <span className="relative flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-success opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-success"></span>
            </span>
          )}
          <span className="font-semibold">{isListening ? t('translation.listening') : t('translation.notListening')}</span>
        </div>
      </div>
      
      <div 
        className={`
          min-h-[140px] p-6 bg-background rounded-2xl border-2 
          ${isListening ? 'border-success/30 shadow-success-glow' : 'border-border'}
          transition-all duration-300 ease-out
        `}
        aria-live="polite"
        aria-atomic="true"
      >
        <p className="text-display-md text-foreground leading-relaxed font-medium">
          {text || (
            <span className="text-muted-foreground text-body-xl">
              {t('translation.placeholder')}
            </span>
          )}
        </p>
      </div>

      <div className="flex flex-wrap gap-5 mt-5 text-body-md text-muted-foreground">
        <span className="flex items-center gap-2">
          <span className="font-semibold text-foreground">{t('translation.language')}:</span> 
          <span className="px-3 py-1 bg-muted rounded-lg">{language === 'en' ? 'English' : 'हिंदी'}</span>
        </span>
        <span className="flex items-center gap-2">
          <span className="font-semibold text-foreground">{t('translation.status')}:</span>
          <span className={`px-3 py-1 rounded-lg ${isListening ? 'bg-success/15 text-success' : 'bg-muted'}`}>
            {isListening ? t('translation.listening') : t('translation.notListening')}
          </span>
        </span>
      </div>
    </div>
  );
}
