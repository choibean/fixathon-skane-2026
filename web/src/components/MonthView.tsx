import { num, type Month } from '@/api/client';
import { Stat } from '@/components/Stat';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';

export default function MonthView({ month }: { month?: Month }) {
  if (!month) return <div role="status" aria-label="Running the rolling simulation" className="space-y-6"><Skeleton className="h-32 rounded-xl" /><Skeleton className="h-96 rounded-xl" /></div>;
  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-3">
        <Stat label="Baseline bill" digits={0} value={month.baseline?.total_sek} unit="SEK" />
        <Stat label="Smart bill" digits={0} delay={100} value={month.smart?.total_sek} unit="SEK" />
        <Stat label="Estimated savings" digits={0} delay={200} value={month.savings?.total_sek} unit="SEK" className="text-success" />
      </div>
      <Card>
        <CardHeader className="gap-1">
          <CardTitle role="heading" aria-level={2} className="text-xl tracking-tight">Rolling billing simulation</CardTitle>
          <CardDescription>December 1–11, 2026. Weekday operations with month-to-date peak state carried forward.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Table className="tabular-nums">
            <TableHeader>
              <TableRow>
                <TableHead>Date</TableHead>
                <TableHead className="text-right">Baseline hourly peak</TableHead>
                <TableHead className="text-right">Optimized hourly peak</TableHead>
                <TableHead className="text-right">Difference</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {month.days?.map((d, i) => (
                <TableRow key={d.date} style={{ animationDelay: `${300 + i * 60}ms` }} className="animate-in fade-in slide-in-from-left-2 fill-mode-backwards duration-500">
                  <TableCell className="py-4 font-medium">{d.date}</TableCell>
                  <TableCell className="text-right">{num(d.baseline_peak_kw)} kW</TableCell>
                  <TableCell className="text-right">{num(d.smart_peak_kw)} kW</TableCell>
                  <TableCell className="text-right font-semibold text-success">{num(d.baseline_peak_kw - d.smart_peak_kw)} kW</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
          <p className="text-xs text-muted-foreground">This is a partial-month simulation; annual results use explicit seasonal assumptions.</p>
        </CardContent>
      </Card>
    </div>
  );
}
