import { useLanguage } from '@/contexts/LanguageContext';

export function LanguageToggle() {
  const { language, setLanguage } = useLanguage();

  return (
    <div className="lang-toggle" role="group" aria-label="Language selection">
      <button
        onClick={() => setLanguage('en')}
        className={`lang-toggle-btn ${language === 'en' ? 'lang-toggle-btn-active' : ''}`}
        aria-pressed={language === 'en'}
      >
        English
      </button>
      <button
        onClick={() => setLanguage('hi')}
        className={`lang-toggle-btn ${language === 'hi' ? 'lang-toggle-btn-active' : ''}`}
        aria-pressed={language === 'hi'}
      >
        हिंदी
      </button>
    </div>
  );
}
