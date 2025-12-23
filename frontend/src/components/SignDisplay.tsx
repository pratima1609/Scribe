import { Hand, Heart, Sparkles, Zap } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { useLanguage } from '@/contexts/LanguageContext';

interface EmotionInfo {
  emotion?: string;
  enhanced: boolean;
  similarity?: number;
}

interface SignDisplayProps {
  currentSign?: string;
  gloss?: string;
  imageUrl?: string;
  emotionInfo?: EmotionInfo;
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

const emotionEmojis: Record<string, string> = {
  happy: '😊',
  sad: '😢',
  grateful: '🙏',
  excited: '🤩',
  surprised: '😲',
  angry: '😠',
  confused: '😕',
  neutral: '😐',
};

export function SignDisplay({ currentSign, gloss, imageUrl, emotionInfo }: SignDisplayProps) {
  const { t } = useLanguage();

  const getSignVisual = (sign: string) => {
    return signImages[sign.toUpperCase()] || '🤟';
  };

  return (
    <div className="sign-display w-full h-full min-h-[300px] lg:min-h-[400px] flex flex-col items-center justify-center p-8">
      {currentSign ? (
        <div className="text-center animate-fade-in">
          {/* Emotion Enhancement Badge */}
          {emotionInfo?.enhanced && (
            <div className="mb-4 flex justify-center">
              <Badge variant="secondary" className="bg-pink-100 dark:bg-pink-900 text-pink-700 dark:text-pink-300 border-pink-200 dark:border-pink-800">
                <Heart className="w-3 h-3 mr-1" />
                AI Enhanced: {emotionInfo.emotion} {emotionEmojis[emotionInfo.emotion || 'neutral']}
              </Badge>
            </div>
          )}

          <div className="text-[120px] lg:text-[160px] mb-6 relative" role="img" aria-label={`ISL sign for ${currentSign}`}>
            {imageUrl ? (
              <div className="relative">
                <img
                  src={imageUrl}
                  alt={`${currentSign} sign`}
                  className="mx-auto w-52 h-52 object-contain rounded-xl border border-border shadow-sm"
                />
                {emotionInfo?.enhanced && (
                  <div className="absolute -top-2 -right-2 w-8 h-8 bg-pink-500 rounded-full flex items-center justify-center animate-pulse">
                    <Sparkles className="w-4 h-4 text-white" />
                  </div>
                )}
              </div>
            ) : (
              <div className="relative inline-block">
                {getSignVisual(currentSign)}
                {emotionInfo?.enhanced && (
                  <div className="absolute -top-4 -right-4 w-6 h-6 bg-pink-500 rounded-full flex items-center justify-center animate-pulse">
                    <Sparkles className="w-3 h-3 text-white" />
                  </div>
                )}
              </div>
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

          {/* Additional Info */}
          <div className="mt-4 flex flex-col items-center gap-2">
            {emotionInfo?.similarity && (
              <div className="flex items-center gap-1 text-xs text-muted-foreground">
                <Zap className="w-3 h-3" />
                <span>Match: {Math.round(emotionInfo.similarity * 100)}%</span>
              </div>
            )}

            {emotionInfo?.enhanced && (
              <div className="text-xs text-pink-600 dark:text-pink-400 font-medium">
                ✨ Enhanced with {emotionInfo.emotion} emotion
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="text-center text-muted-foreground">
          <Hand className="w-20 h-20 mx-auto mb-4 opacity-30" strokeWidth={1.5} />
          <p className="text-body-lg">{t('signDisplay.placeholder')}</p>
          <p className="text-body-sm mt-2 opacity-60">Speak or type to see AI-enhanced signs</p>
        </div>
      )}
    </div>
  );
}
