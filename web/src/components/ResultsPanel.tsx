import { useEffect, useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import SavingsSummary from '@/components/SavingsSummary';
import { FullValue, type Extras } from '@/components/Extras';

type Company = { slug: string; name: string; has_meter: boolean; has_results: boolean; analysed_at?: number; tariff_id?: string };

/** Final tab: the uploaded company's savings, full package, in one place. */
export default function ResultsPanel() {
  const [companies, setCompanies] = useState<Company[]>();
  const [slug, setSlug] = useState('');
  const [res, setRes] = useState<Record<string, unknown>>();
  useEffect(() => {
    fetch('/api/onboard/companies').then(r => r.json()).then(({ companies: cs }: { companies: Company[] }) => {
      const list = cs.filter(c => c.has_results).sort((a, b) => (b.analysed_at ?? 0) - (a.analysed_at ?? 0));
      setCompanies(list);
      const q = new URLSearchParams(window.location.search).get('site')?.replace(/^onboard:/, '');
      setSlug(list.find(c => c.slug === q)?.slug ?? list[0]?.slug ?? '');
    }).catch(() => setCompanies([]));
  }, []);
  useEffect(() => {
    if (!slug) return;
    setRes(undefined);
    fetch(`/api/onboard/company/${slug}`).then(r => r.json()).then(c => setRes(c.results ?? undefined)).catch(() => undefined);
  }, [slug]);

  if (companies && !companies.length) return (
    <Card><CardContent className="space-y-3 py-10 text-center">
      <p className="text-lg font-semibold">Upload your data in Get started first</p>
      <Button onClick={() => { window.location.hash = 'onboard'; }}>Go to Get started</Button>
    </CardContent></Card>
  );
  if (!res) return <Skeleton className="h-64 rounded-xl" />;
  return (
    <div className="space-y-6">
      {companies && companies.length > 1 && (
        <label className="grid max-w-xs gap-1 text-sm">Company
          <select className="h-9 rounded-md border bg-transparent px-2" value={slug} onChange={e => setSlug(e.target.value)}>
            {companies.map(c => <option key={c.slug} value={c.slug}>{c.name}</option>)}</select></label>
      )}
      <SavingsSummary res={res} />
      {res.value ? <FullValue extras={{ value: { available: true, ...(res.value as object) } } as unknown as Extras} title="Full package, included from day one" /> : null}
      <div className="flex flex-wrap gap-3">
        <Button onClick={() => { history.replaceState(null, '', `?site=onboard:${slug}#automate`); window.dispatchEvent(new HashChangeEvent('hashchange')); window.scrollTo(0, 0); }}>Tomorrow's plan →</Button>
        <Button variant="outline" asChild><a href={`/api/onboard/record/${slug}.csv`} download>Download energy record (CSV)</a></Button>
      </div>
    </div>
  );
}
