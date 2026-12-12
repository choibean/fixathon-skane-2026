import { useState } from 'react';
import { Check, Copy } from 'lucide-react';
import type { Result } from '@/api/client';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group';

export default function OperatorPhone({ messages }: { messages: Result['operator_plan'] }) {
  const [lang, setLang] = useState<'en' | 'sv'>('en');
  const [copied, setCopied] = useState(false);
  const message = messages?.[lang] ?? '';
  return (
    <Card className="h-full">
      <CardHeader className="flex items-start justify-between gap-4">
        <div className="space-y-1">
          <CardTitle role="heading" aria-level={2} className="text-xl tracking-tight">Operator briefing</CardTitle>
          <CardDescription>Ready to send to the floor as a text message.</CardDescription>
        </div>
        <ToggleGroup type="single" variant="outline" size="sm" value={lang} onValueChange={v => { if (v) setLang(v as 'en' | 'sv'); }} aria-label="Briefing language">
          <ToggleGroupItem value="en" aria-label="English">EN</ToggleGroupItem>
          <ToggleGroupItem value="sv" aria-label="Swedish">SV</ToggleGroupItem>
        </ToggleGroup>
      </CardHeader>
      <CardContent className="flex flex-1 flex-col items-start gap-4">
        <p key={lang} lang={lang} tabIndex={0} className="animate-in fade-in slide-in-from-bottom-2 duration-300 max-h-72 w-full max-w-md overflow-auto rounded-lg rounded-bl-xs bg-muted p-4 text-sm leading-6 whitespace-pre-wrap">{message}</p>
        <Button variant="secondary" size="sm" className="mt-auto" onClick={() => {
          void navigator.clipboard.writeText(message).then(() => { setCopied(true); setTimeout(() => setCopied(false), 2000); });
        }}>
          {copied ? <Check className="text-success animate-in zoom-in-0 spin-in-45" /> : <Copy className="transition-transform group-hover/button:-translate-y-0.5" />} <span aria-live="polite">{copied ? 'Copied' : 'Copy message'}</span>
        </Button>
      </CardContent>
    </Card>
  );
}
