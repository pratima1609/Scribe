import { createContext, useContext, useState, ReactNode } from 'react';

type Language = 'en' | 'hi';

interface LanguageContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  t: (key: string) => string;
}

const translations: Record<Language, Record<string, string>> = {
  en: {
    // Landing
    'landing.headline': 'Real-time Speech to Sign Language',
    'landing.subtext': 'Scribe helps deaf users understand spoken English and Hindi through clear, visual Indian Sign Language.',
    'landing.cta': 'Start Translation',
    
    // Translation
    'translation.title': 'Translation',
    'translation.liveTranscription': 'Live Transcription',
    'translation.startListening': 'Start Listening',
    'translation.stopListening': 'Stop',
    'translation.listening': 'Listening...',
    'translation.notListening': 'Not Listening',
    'translation.placeholder': 'Tap "Start Listening" to begin...',
    'translation.language': 'Language',
    'translation.status': 'Status',
    
    // Emergency
    'emergency.title': 'Emergency & Quick Phrases',
    'emergency.subtitle': 'Tap any phrase to display the sign',
    'emergency.back': 'Back to Translation',
    'emergency.medical': 'Medical',
    'emergency.safety': 'Safety',
    'emergency.communication': 'Communication',
    
    // Medical phrases
    'phrase.needHelp': 'I need help',
    'phrase.callAmbulance': 'Call an ambulance',
    'phrase.nearestHospital': 'Nearest hospital',
    
    // Safety phrases
    'phrase.inDanger': 'I am in danger',
    'phrase.callPolice': 'Call the police',
    
    // Communication phrases
    'phrase.iAmDeaf': 'I am deaf',
    'phrase.speakSlowly': 'Please speak slowly',
    'phrase.writeItDown': 'Please write it down',
    
    // Speak For Me
    'speakForMe.title': 'Speak for Me',
    'speakForMe.subtitle': 'Let your device speak for you',
    'speakForMe.selectCategory': 'Select a category',
    'speakForMe.quickPhrases': 'Quick phrases',
    'speakForMe.customLabel': 'Or type your own message',
    'speakForMe.customPlaceholder': 'Type what you want to say...',
    'speakForMe.speakNow': 'Speak Now',
    'speakForMe.speaking': 'Speaking...',
    'speakForMe.lastSpoken': 'Last spoken',
    'speakForMe.back': 'Back to Translation',
    
    // Common
    'nav.emergency': 'Emergency',
    'nav.translation': 'Translation',
    'signDisplay.title': 'ISL Sign Display',
    'signDisplay.placeholder': 'Sign will appear here',
  },
  hi: {
    // Landing
    'landing.headline': 'वास्तविक समय में भाषण से सांकेतिक भाषा',
    'landing.subtext': 'स्क्राइब बधिर उपयोगकर्ताओं को स्पष्ट, दृश्य भारतीय सांकेतिक भाषा के माध्यम से बोली जाने वाली अंग्रेजी और हिंदी को समझने में मदद करता है।',
    'landing.cta': 'अनुवाद शुरू करें',
    
    // Translation
    'translation.title': 'अनुवाद',
    'translation.liveTranscription': 'लाइव ट्रांसक्रिप्शन',
    'translation.startListening': 'सुनना शुरू करें',
    'translation.stopListening': 'रुकें',
    'translation.listening': 'सुन रहा है...',
    'translation.notListening': 'नहीं सुन रहा',
    'translation.placeholder': 'शुरू करने के लिए "सुनना शुरू करें" टैप करें...',
    'translation.language': 'भाषा',
    'translation.status': 'स्थिति',
    
    // Emergency
    'emergency.title': 'आपातकाल और त्वरित वाक्य',
    'emergency.subtitle': 'संकेत प्रदर्शित करने के लिए किसी भी वाक्य पर टैप करें',
    'emergency.back': 'अनुवाद पर वापस जाएं',
    'emergency.medical': 'चिकित्सा',
    'emergency.safety': 'सुरक्षा',
    'emergency.communication': 'संचार',
    
    // Medical phrases
    'phrase.needHelp': 'मुझे मदद चाहिए',
    'phrase.callAmbulance': 'एम्बुलेंस बुलाएं',
    'phrase.nearestHospital': 'निकटतम अस्पताल',
    
    // Safety phrases
    'phrase.inDanger': 'मैं खतरे में हूं',
    'phrase.callPolice': 'पुलिस को बुलाएं',
    
    // Communication phrases
    'phrase.iAmDeaf': 'मैं बधिर हूं',
    'phrase.speakSlowly': 'कृपया धीरे बोलें',
    'phrase.writeItDown': 'कृपया लिख दें',
    
    // Speak For Me
    'speakForMe.title': 'मेरे लिए बोलें',
    'speakForMe.subtitle': 'अपने डिवाइस को आपके लिए बोलने दें',
    'speakForMe.selectCategory': 'एक श्रेणी चुनें',
    'speakForMe.quickPhrases': 'त्वरित वाक्य',
    'speakForMe.customLabel': 'या अपना संदेश टाइप करें',
    'speakForMe.customPlaceholder': 'जो कहना है वह टाइप करें...',
    'speakForMe.speakNow': 'अभी बोलें',
    'speakForMe.speaking': 'बोल रहा है...',
    'speakForMe.lastSpoken': 'पिछला बोला गया',
    'speakForMe.back': 'अनुवाद पर वापस जाएं',
    
    // Common
    'nav.emergency': 'आपातकाल',
    'nav.translation': 'अनुवाद',
    'signDisplay.title': 'ISL संकेत प्रदर्शन',
    'signDisplay.placeholder': 'संकेत यहां दिखाई देगा',
  },
};

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguage] = useState<Language>('en');

  const t = (key: string): string => {
    return translations[language][key] || key;
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
}
