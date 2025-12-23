import { Mic, Square } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useLanguage } from '@/contexts/LanguageContext';

interface TranscriptionControlsProps {
  isListening: boolean;
  onStartListening: () => void;
  onStopListening: () => void;
}

export function TranscriptionControls({
  isListening,
  onStartListening,
  onStopListening,
}: TranscriptionControlsProps) {
  const { t } = useLanguage();

  return (
    <div className="flex flex-col sm:flex-row gap-4">
      {!isListening ? (
        <Button
          onClick={onStartListening}
          variant="success"
          size="xl"
          className="flex-1"
          aria-label={t('translation.startListening')}
        >
          <Mic className="w-6 h-6" />
          {t('translation.startListening')}
        </Button>
      ) : (
        <Button
          onClick={onStopListening}
          variant="destructive"
          size="xl"
          className="flex-1 animate-gentle-pulse"
          aria-label={t('translation.stopListening')}
        >
          <Square className="w-5 h-5" />
          {t('translation.stopListening')}
        </Button>
      )}
    </div>
  );
}
