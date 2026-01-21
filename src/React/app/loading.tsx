export default function Loading() {
  return (
    <div className="min-h-screen bg-background p-4 md:p-8">
      <div className="mx-auto max-w-7xl space-y-8">
        {/* Header Skeleton */}
        <div className="space-y-2">
          <div className="h-10 w-2/3 animate-pulse rounded-lg bg-muted" />
          <div className="h-6 w-1/2 animate-pulse rounded-lg bg-muted" />
        </div>

        {/* Stats Grid Skeleton */}
        <div className="grid gap-4 md:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <div
              key={i}
              className="h-32 animate-pulse rounded-lg bg-card border border-border/50"
            />
          ))}
        </div>

        {/* Main Chart Skeleton */}
        <div className="h-[600px] animate-pulse rounded-lg bg-card border border-border/50" />

        {/* Insights Grid Skeleton */}
        <div className="grid gap-4 md:grid-cols-2">
          {[1, 2].map((i) => (
            <div
              key={i}
              className="h-80 animate-pulse rounded-lg bg-card border border-border/50"
            />
          ))}
        </div>
      </div>
    </div>
  );
}
