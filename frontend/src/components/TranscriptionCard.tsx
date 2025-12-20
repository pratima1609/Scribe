import { useLanguage } from '@/contexts/LanguageContext';

interface TranscriptionCardProps {
  text: string;
  isListening: boolean;
}

export function TranscriptionCard({ text, isListening }: TranscriptionCardProps) {
  const { t, language } = useLanguage();

  return (
    <div className="transcription-card">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-body-lg font-semibold text-foreground">
          {t('translation.liveTranscription')}
        </h2>
        <div className={`status-indicator ${isListening ? 'status-indicator-listening' : 'status-indicator-idle'}`}>
          {isListening && (
            <span className="relative flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-success opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-success"></span>
            </span>
          )}
          <span>{isListening ? t('translation.listening') : t('translation.notListening')}</span>
        </div>
      </div>
      
      <div 
        className="min-h-[120px] p-4 bg-background rounded-xl border border-border"
        aria-live="polite"
        aria-atomic="true"
      >
        <p className="text-display-md text-foreground leading-relaxed">
          {text || (
            <span className="text-muted-foreground text-body-lg">
              {t('translation.placeholder')}
            </span>
          )}
        </p>
      </div>

      <div className="flex flex-wrap gap-4 mt-4 text-body-sm text-muted-foreground">
        <span>
          <strong>{t('translation.language')}:</strong> {language === 'en' ? 'English' : 'हिंदी'}
        </span>
        <span>
          <strong>{t('translation.status')}:</strong> {isListening ? t('translation.listening') : t('translation.notListening')}
        </span>
      </div>
    </div>
  );
}
