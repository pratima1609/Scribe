import { useLanguage } from '@/contexts/LanguageContext';

interface PhraseButtonProps {
  phraseKey: string;
  onClick: () => void;
}

export function PhraseButton({ phraseKey, onClick }: PhraseButtonProps) {
  const { t } = useLanguage();
  
  return (
    <button
      onClick={onClick}
      className="phrase-btn"
      aria-label={t(phraseKey)}
    >
      {t(phraseKey)}
    </button>
  );
}
