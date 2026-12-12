import { useState } from 'react';
import { Zap } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';

/** Demo sign-in: nothing is checked or sent anywhere. It only sets a flag in this browser tab. */
export const signedIn = () => sessionStorage.getItem('pw_signed_in') === '1';

export default function SignIn({ onDone }: { onDone: () => void }) {
  const [email, setEmail] = useState('anna@exempelharderi.se');
  const [pw, setPw] = useState('demo-password');
  const go = () => { sessionStorage.setItem('pw_signed_in', '1'); sessionStorage.setItem('pw_user', email); onDone(); };
  const input = 'h-11 w-full rounded-lg border bg-background px-3 text-sm outline-none focus:ring-2 focus:ring-primary/50';
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <div className="relative hidden overflow-hidden bg-gradient-to-br from-primary/30 via-primary/10 to-background p-12 lg:flex lg:flex-col lg:justify-between">
        <div className="flex items-center gap-2 text-lg font-semibold"><Zap className="size-5 text-primary" />PeakShift</div>
        <div className="space-y-4">
          <h1 className="text-5xl font-semibold leading-tight tracking-tight">Turn your peaks<br />into income.</h1>
          <p className="max-w-md text-lg text-muted-foreground">Send us your meter data, your bill and your machine list. Every evening your shift lead gets a short plan. You only pay from what you save.</p>
          <div className="flex gap-6 pt-4 text-sm">
            <div><div className="text-2xl font-semibold text-primary">0 kr</div><div className="text-muted-foreground">to get started</div></div>
            <div><div className="text-2xl font-semibold text-primary">1 hour</div><div className="text-muted-foreground">of your time, once</div></div>
            <div><div className="text-2xl font-semibold text-primary">30 %</div><div className="text-muted-foreground">of measured savings</div></div>
          </div>
        </div>
        <p className="text-xs text-muted-foreground">Swedish grid tariffs · SE4 prices · SMHI weather</p>
      </div>
      <div className="flex items-center justify-center p-6">
        <Card className="w-full max-w-sm"><CardContent className="space-y-5 pt-8">
          <Button size="lg" className="w-full" onClick={go}>Continue in demo version</Button>
          <div className="flex items-center gap-3 text-xs text-muted-foreground"><span className="h-px flex-1 bg-border" />or sign in<span className="h-px flex-1 bg-border" /></div>
          <div className="space-y-1"><h2 className="text-2xl font-semibold">Sign in</h2><p className="text-sm text-muted-foreground">to your factory's energy plan</p></div>
          <form className="space-y-3" onSubmit={e => { e.preventDefault(); go(); }}>
            <label className="grid gap-1 text-sm"><span className="text-muted-foreground">Work email</span><input className={input} type="email" value={email} onChange={e => setEmail(e.target.value)} /></label>
            <label className="grid gap-1 text-sm"><span className="text-muted-foreground">Password</span><input className={input} type="password" value={pw} onChange={e => setPw(e.target.value)} /></label>
            <Button type="submit" size="lg" variant="outline" className="w-full">Sign in</Button>
          </form>
          <div className="flex items-center gap-3 text-xs text-muted-foreground"><span className="h-px flex-1 bg-border" />or<span className="h-px flex-1 bg-border" /></div>
          <Button variant="outline" size="lg" className="w-full" onClick={go}>Continue with Microsoft</Button>
          <p className="text-center text-xs text-muted-foreground">New customer? <button className="font-medium text-primary underline-offset-2 hover:underline" onClick={go}>Start a free analysis</button></p>
          <p className="text-center text-[11px] text-muted-foreground">Demo only: no account is checked and nothing is sent.</p>
        </CardContent></Card>
      </div>
    </div>);
}
