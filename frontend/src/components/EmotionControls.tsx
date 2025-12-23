import { Switch } from '@/components/ui/switch';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Heart, Sparkles, TrendingUp } from 'lucide-react';

type EmotionOption = {
  value: string;
  label: string;
  emoji: string;
};

type EmotionControlsProps = {
  selectedEmotion: string;
  onEmotionChange: (emotion: string) => void;
  emotionEnabled: boolean;
  onEmotionToggle: (enabled: boolean) => void;
  emotionOptions: EmotionOption[];
  stats: { enhanced: number; total: number };
};

export function EmotionControls({
  selectedEmotion,
  onEmotionChange,
  emotionEnabled,
  onEmotionToggle,
  emotionOptions,
  stats
}: EmotionControlsProps) {
  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Heart className="w-5 h-5 text-pink-600" />
          <h3 className="text-lg font-semibold">AI Emotion Enhancement</h3>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-sm text-muted-foreground">Enable</span>
          <Switch
            checked={emotionEnabled}
            onCheckedChange={onEmotionToggle}
            aria-label="Toggle emotion enhancement"
          />
        </div>
      </div>

      {/* Stats */}
      {stats.total > 0 && (
        <div className="flex items-center gap-4 p-3 bg-muted/50 rounded-lg">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-yellow-600" />
            <span className="text-sm font-medium">{stats.enhanced} Enhanced</span>
          </div>
          <div className="flex items-center gap-2">
            <TrendingUp className="w-4 h-4 text-blue-600" />
            <span className="text-sm font-medium">{stats.total} Total Signs</span>
          </div>
          {stats.total > 0 && (
            <Badge variant="secondary" className="ml-auto">
              {Math.round((stats.enhanced / stats.total) * 100)}% Enhanced
            </Badge>
          )}
        </div>
      )}

      {/* Emotion Selection */}
      {emotionEnabled && (
        <div className="space-y-3">
          <h4 className="text-sm font-medium text-muted-foreground">Select Emotion</h4>
          <div className="grid grid-cols-3 gap-2">
            {emotionOptions.map((option) => (
              <Button
                key={option.value}
                variant={selectedEmotion === option.value ? "default" : "outline"}
                size="sm"
                onClick={() => onEmotionChange(option.value)}
                className="flex items-center gap-2 text-xs"
              >
                <span>{option.emoji}</span>
                <span>{option.label}</span>
              </Button>
            ))}
          </div>
          
          {/* Description */}
          <div className="text-xs text-muted-foreground p-3 bg-muted/30 rounded-lg">
            {selectedEmotion === 'auto' ? (
              <p>🤖 <strong>Auto Detect:</strong> AI will automatically detect emotions from your text and apply appropriate facial expressions to signs.</p>
            ) : (
              <p>🎭 <strong>Manual Mode:</strong> All signs will be enhanced with the selected emotion regardless of text content.</p>
            )}
          </div>
        </div>
      )}

      {/* Info */}
      <div className="text-xs text-muted-foreground">
        <p>💡 Emotion enhancement adds facial expressions and emotional context to sign language illustrations while preserving accurate hand positions.</p>
      </div>
    </div>
  );
}