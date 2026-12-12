import { useId, type ComponentProps } from 'react';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { cn } from '@/lib/utils';

const wrap = 'min-w-0 space-y-2';

export function Picker({ label, value, options, onChange, placeholder, disabled, className }: { label: string; value: string; options: { id: string; name: string }[]; onChange: (v: string) => void; placeholder?: string; disabled?: boolean; className?: string }) {
  const id = useId();
  return (
    <div className={cn(wrap, className)}>
      <Label htmlFor={id} className="text-muted-foreground">{label}</Label>
      <Select value={value} onValueChange={onChange} disabled={disabled}>
        <SelectTrigger id={id} className="w-full"><SelectValue placeholder={placeholder} /></SelectTrigger>
        <SelectContent position="popper">{options.map(o => <SelectItem key={o.id} value={o.id}>{o.name}</SelectItem>)}</SelectContent>
      </Select>
    </div>
  );
}

export function TextField({ label, className, ...props }: ComponentProps<'input'> & { label: string }) {
  const id = useId();
  return (
    <div className={cn(wrap, className)}>
      <Label htmlFor={id} className="text-muted-foreground">{label}</Label>
      <Input id={id} {...props} />
    </div>
  );
}
