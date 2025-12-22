import { Hand } from 'lucide-react';
import { useLanguage } from '@/contexts/LanguageContext';

interface SignDisplayProps {
  currentSign?: string;
  gloss?: string;
  imageUrl?: string;
}

// Mock sign images - in production, these would be actual ISL images
const signImages: Record<string, string> = {
  HELLO: '👋',
  HELP: '🆘',
  THANK: '🙏',
  YOU: '👆',
  PLEASE: '🙏',
  HOSPITAL: '🏥',
  POLICE: '👮',
  AMBULANCE: '🚑',
  DANGER: '⚠️',
  DEAF: '🧏',
  SLOW: '🐢',
  WRITE: '✍️',
  NEED: '❗',
  CALL: '📞',
};

export function SignDisplay({ currentSign, gloss, imageUrl }: SignDisplayProps) {
  const { t } = useLanguage();

  const getSignVisual = (sign: string) => {
    return signImages[sign.toUpperCase()] || '🤟';
  };

  return (
    <div className="sign-display w-full h-full min-h-[300px] lg:min-h-[400px] flex flex-col items-center justify-center p-8">
      {currentSign ? (
        <div className="text-center animate-fade-in">
          <div className="text-[120px] lg:text-[160px] mb-6" role="img" aria-label={`ISL sign for ${currentSign}`}>
            {imageUrl ? (
              <img
                src={imageUrl}
                alt={`${currentSign} sign`}
                className="mx-auto w-52 h-52 object-contain rounded-xl border border-border shadow-sm"
              />
            ) : (
              getSignVisual(currentSign)
            )}
          </div>
          <p className="text-display-md text-foreground font-semibold uppercase tracking-wide">
            {currentSign}
          </p>
          {gloss && (
            <p className="text-body-md text-muted-foreground mt-2">
              Gloss: {gloss}
            </p>
          )}
        </div>
      ) : (
        <div className="text-center text-muted-foreground">
          <Hand className="w-20 h-20 mx-auto mb-4 opacity-30" strokeWidth={1.5} />
          <p className="text-body-lg">{t('signDisplay.placeholder')}</p>
        </div>
      )}
    </div>
  );
}
