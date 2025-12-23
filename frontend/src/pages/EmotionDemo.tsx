import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Hand, ArrowLeft, Heart, Sparkles, RefreshCw, Database } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { SignDisplay } from '@/components/SignDisplay';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

type EmotionDemoResult = {
  gloss: string;
  emotion: string;
  enhanced: boolean;
  similarity?: number;
  imageUrl?: string;
};

const DEMO_TEXTS = [
  { text: "Thank you so much!", emotion: "grateful", description: "Gratitude expression" },
  { text: "Hello everyone!", emotion: "happy", description: "Cheerful greeting" },
  { text: "I'm sorry about that", emotion: "sad", description: "Apologetic tone" },
  { text: "This is amazing!", emotion: "excited", description: "Excitement and joy" },
  { text: "Please help me", emotion: "neutral", description: "Polite request" },
  { text: "Goodbye friends", emotion: "neutral", description: "Farewell message" },
];

const EMOTIONS = [
  { value: 'auto', label: 'Auto Detect', emoji: '🤖' },
  { value: 'happy', label: 'Happy', emoji: '😊' },
  { value: 'sad', label: 'Sad', emoji: '😢' },
  { value: 'grateful', label: 'Grateful', emoji: '🙏' },
  { value: 'excited', label: 'Excited', emoji: '🤩' },
  { value: 'surprised', label: 'Surprised', emoji: '😲' },
  { value: 'angry', label: 'Angry', emoji: '😠' },
  { value: 'confused', label: 'Confused', emoji: '😕' },
  { value: 'neutral', label: 'Neutral', emoji: '😐' },
];

export default function EmotionDemo() {
  const navigate = useNavigate();
  const [inputText, setInputText] = useState('');
  const [selectedEmotion, setSelectedEmotion] = useState('auto');
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState<EmotionDemoResult[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [dbStats, setDbStats] = useState<any>(null);

  // Load database stats
  const loadDbStats = useCallback(async () => {
    try {
      const response = await fetch(`${API_BASE}/api/database-stats`);
      if (response.ok) {
        const stats = await response.json();
        setDbStats(stats);
      }
    } catch (err) {
      console.warn('Could not load database stats:', err);
    }
  }, []);

  // Load stats on component mount
  useState(() => {
    loadDbStats();
  });

  const processText = useCallback(async (text: string, emotion: string = selectedEmotion) => {
    setIsLoading(true);
    setError(null);

    try {
      const form = new FormData();
      form.append('text', text);
      form.append('apply_emotion', 'true');
      if (emotion !== 'auto') {
        form.append('emotion', emotion);
      }
      form.append('auto_detect_emotion', (emotion === 'auto').toString());

      const response = await fetch(`${API_BASE}/api/emotion-translate`, {
        method: 'POST',
        body: form,
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();
      
      // Convert API response to demo results
      const demoResults: EmotionDemoResult[] = data.signs?.map((sign: any) => ({
        gloss: sign.gloss,
        emotion: sign.emotion || 'neutral',
        enhanced: sign.emotion_enhanced || false,
        similarity: sign.similarity,
        imageUrl: sign.image_url ? `${API_BASE}${sign.image_url}` : undefined,
      })) || [];

      setResults(demoResults);

    } catch (err) {
      setError(`Failed to process text: ${err}`);
      setResults([]);
    } finally {
      setIsLoading(false);
    }
  }, [selectedEmotion]);

  const handleDemoText = (demoText: string) => {
    setInputText(demoText);
    processText(demoText);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (inputText.trim()) {
      processText(inputText.trim());
    }
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="w-full py-4 px-4 lg:px-6 border-b border-border">
        <div className="container flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button 
              variant="ghost" 
              size="icon" 
              onClick={() => navigate('/translate')}
              aria-label="Go back to translation"
            >
              <ArrowLeft className="w-5 h-5" />
            </Button>
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-pink-600 rounded-lg flex items-center justify-center">
                <Heart className="w-5 h-5 text-white" />
              </div>
              <span className="text-lg font-bold text-foreground">Emotion Demo</span>
            </div>
          </div>
          
          <Button
            variant="outline"
            size="sm"
            onClick={loadDbStats}
            className="flex items-center gap-2"
          >
            <RefreshCw className="w-4 h-4" />
            Refresh Stats
          </Button>
        </div>
      </header>

      <div className="container mx-auto p-6 space-y-6">
        {/* Database Stats */}
        {dbStats && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Database className="w-5 h-5" />
                Database Status
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-primary">{dbStats.total_signs}</div>
                  <div className="text-sm text-muted-foreground">Total Signs</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-600">{Object.keys(dbStats.languages).length}</div>
                  <div className="text-sm text-muted-foreground">Languages</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-pink-600">
                    {dbStats.emotion_enhancement_enabled ? '✓' : '✗'}
                  </div>
                  <div className="text-sm text-muted-foreground">AI Emotions</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600">{dbStats.sample_glosses?.length || 0}</div>
                  <div className="text-sm text-muted-foreground">Sample Glosses</div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Input Panel */}
          <Card>
            <CardHeader>
              <CardTitle>Test Emotion Enhancement</CardTitle>
              <CardDescription>
                Enter text to see how AI adds emotions to sign language
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Custom Input */}
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <Label htmlFor="text-input">Enter Text</Label>
                  <Input
                    id="text-input"
                    value={inputText}
                    onChange={(e) => setInputText(e.target.value)}
                    placeholder="Type something like 'Thank you so much!'"
                    className="mt-1"
                  />
                </div>

                <div>
                  <Label htmlFor="emotion-select">Emotion Mode</Label>
                  <Select value={selectedEmotion} onValueChange={setSelectedEmotion}>
                    <SelectTrigger className="mt-1">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {EMOTIONS.map((emotion) => (
                        <SelectItem key={emotion.value} value={emotion.value}>
                          <span className="flex items-center gap-2">
                            <span>{emotion.emoji}</span>
                            <span>{emotion.label}</span>
                          </span>
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <Button type="submit" disabled={!inputText.trim() || isLoading} className="w-full">
                  {isLoading ? (
                    <>
                      <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
                      Processing...
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-4 h-4 mr-2" />
                      Enhance with AI
                    </>
                  )}
                </Button>
              </form>

              {/* Demo Buttons */}
              <div className="space-y-2">
                <Label>Quick Demo Texts</Label>
                <div className="grid grid-cols-1 gap-2">
                  {DEMO_TEXTS.map((demo, index) => (
                    <Button
                      key={index}
                      variant="outline"
                      size="sm"
                      onClick={() => handleDemoText(demo.text)}
                      disabled={isLoading}
                      className="justify-start text-left"
                    >
                      <span className="mr-2">{EMOTIONS.find(e => e.value === demo.emotion)?.emoji || '🤖'}</span>
                      <div>
                        <div className="font-medium">{demo.text}</div>
                        <div className="text-xs text-muted-foreground">{demo.description}</div>
                      </div>
                    </Button>
                  ))}
                </div>
              </div>

              {error && (
                <div className="p-3 rounded-lg bg-destructive/10 text-destructive text-sm border border-destructive/30">
                  {error}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Results Panel */}
          <Card>
            <CardHeader>
              <CardTitle>Enhanced Signs</CardTitle>
              <CardDescription>
                AI-enhanced sign language with emotions
              </CardDescription>
            </CardHeader>
            <CardContent>
              {results.length > 0 ? (
                <div className="space-y-4">
                  {results.map((result, index) => (
                    <div key={index} className="border rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <h3 className="font-semibold">{result.gloss}</h3>
                        <div className="flex items-center gap-2">
                          {result.enhanced && (
                            <Badge variant="secondary" className="bg-pink-100 dark:bg-pink-900 text-pink-700 dark:text-pink-300">
                              <Heart className="w-3 h-3 mr-1" />
                              {result.emotion}
                            </Badge>
                          )}
                          {result.similarity && (
                            <Badge variant="outline">
                              {Math.round(result.similarity * 100)}% match
                            </Badge>
                          )}
                        </div>
                      </div>
                      
                      <SignDisplay
                        currentSign={result.gloss}
                        imageUrl={result.imageUrl}
                        emotionInfo={{
                          emotion: result.emotion,
                          enhanced: result.enhanced,
                          similarity: result.similarity
                        }}
                      />
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center text-muted-foreground py-8">
                  <Sparkles className="w-12 h-12 mx-auto mb-4 opacity-30" />
                  <p>Enter text above to see AI-enhanced signs</p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}