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
    <div className="sign-display w-full h-full min-h-[450px] lg:min-h-[570px] flex flex-col items-center justify-center p-10">
      {currentSign ? (
        <div className="text-center animate-fade-in">
          <div 
            className="text-[210px] lg:text-[270px] mb-8 transform hover:scale-105 transition-transform duration-300" 
            role="img" 
            aria-label={`ISL sign for ${currentSign}`}
          >
            {imageUrl ? (
              <img
                src={imageUrl}
                alt={`${currentSign} sign`}
                className="mx-auto w-80 h-80 lg:w-[430px] lg:h-[430px] object-contain rounded-2xl border-2 border-border shadow-medium hover:shadow-large transition-shadow duration-300"
              />
            ) : (
              getSignVisual(currentSign)
            )}
          </div>
          <p className="text-display-md lg:text-display-lg text-foreground font-bold uppercase tracking-wider">
            {currentSign}
          </p>
          {gloss && (
            <p className="text-body-lg text-muted-foreground mt-4 font-medium">
              Gloss: <span className="text-foreground/80">{gloss}</span>
            </p>
          )}
        </div>
      ) : (
        <div className="text-center text-muted-foreground">
          <div className="w-28 h-28 mx-auto mb-6 rounded-full bg-muted/50 flex items-center justify-center">
            <Hand className="w-14 h-14 opacity-40" strokeWidth={1.5} />
          </div>
          <p className="text-body-xl font-medium">{t('signDisplay.placeholder')}</p>
          <p className="text-body-md mt-2 opacity-70">Start listening to see signs</p>
        </div>
      )}
    </div>
  );
}
