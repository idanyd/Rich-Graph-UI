"use client";

import {
  Bar,
  BarChart,
  XAxis,
  YAxis,
  CartesianGrid,
  ResponsiveContainer,
  Legend,
} from "recharts";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  ChartContainer,
  ChartTooltip,
  ChartTooltipContent,
} from "@/components/ui/chart";
import { TrendingUp, Search, BarChart3, Calendar, RefreshCw } from "lucide-react";
import { Suspense, useState } from "react";
import Loading from "./loading";

interface Trend {
  term: string;
  sep_score: number;
  dec_score: number;
  diff: number;
}

interface TrendsData {
  september_high: Trend[];
  december_high: Trend[];
}

const staticKeywordData = [
  { keyword: "AI Tools", september: 45000, december: 67000 },
  { keyword: "Web Design", september: 32000, december: 38000 },
  { keyword: "Marketing", september: 28000, december: 41000 },
  { keyword: "Analytics", september: 35000, december: 52000 },
  { keyword: "SEO", september: 41000, december: 48000 },
  { keyword: "Cloud", september: 38000, december: 55000 },
];

export default function TrendAnalysisDashboard() {
  const [keywordData, setKeywordData] = useState(staticKeywordData);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dataSource, setDataSource] = useState<"static" | "api">("static");

  const fetchTrends = () => {
    setLoading(true);
    setError(null);
    fetch("http://localhost:8000/api/trends")
      .then((res) => {
        if (!res.ok) throw new Error("Failed to fetch trends");
        return res.json();
      })
      .then((data: TrendsData) => {
        const apiData = [
          ...data.september_high.map((t) => ({
            keyword: t.term,
            september: t.sep_score * 10000,
            december: t.dec_score * 10000,
          })),
          ...data.december_high.map((t) => ({
            keyword: t.term,
            september: t.sep_score * 10000,
            december: t.dec_score * 10000,
          })),
        ].slice(0, 10);
        setKeywordData(apiData);
        setDataSource("api");
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  };

  const totalSeptember = keywordData.reduce(
    (sum, item) => sum + item.september,
    0,
  );
  const totalDecember = keywordData.reduce((sum, item) => sum + item.december, 0);
  const growthRate = totalSeptember > 0 
    ? (((totalDecember - totalSeptember) / totalSeptember) * 100).toFixed(1)
    : "0";

  return (
    <Suspense fallback={<Loading />}>
      <div className="min-h-screen bg-background p-4 md:p-8">
        <div className="mx-auto max-w-7xl space-y-8">
          <div className="flex items-center justify-between">
            <div className="space-y-2">
              <h1 className="text-4xl font-bold tracking-tight text-balance">
                Trend Analysis Dashboard
              </h1>
              <p className="text-lg text-muted-foreground">
                Keyword volume comparison and performance insights
                {dataSource === "static" && " (Static Data)"}
                {dataSource === "api" && " (Live Data)"}
              </p>
            </div>
            <button
              onClick={fetchTrends}
              disabled={loading}
              className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-primary-foreground hover:bg-primary/90 disabled:opacity-50"
            >
              <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
              {loading ? "Fetching..." : "Fetch Live Data"}
            </button>
          </div>

          {error && (
            <div className="rounded-lg border border-red-500 bg-red-50 p-4 text-red-700">
              Error: {error}
            </div>
          )}

          <div className="grid gap-4 md:grid-cols-3">
            <Card className="border-border/50 shadow-sm">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">
                  Total Sept Volume
                </CardTitle>
                <Calendar className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {totalSeptember.toLocaleString()}
                </div>
                <p className="text-xs text-muted-foreground mt-1">
                  Across all keywords
                </p>
              </CardContent>
            </Card>

            <Card className="border-border/50 shadow-sm">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">
                  Total Dec Volume
                </CardTitle>
                <BarChart3 className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {totalDecember.toLocaleString()}
                </div>
                <p className="text-xs text-muted-foreground mt-1">
                  Across all keywords
                </p>
              </CardContent>
            </Card>

            <Card className="border-border/50 shadow-sm bg-primary/5">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">
                  Growth Rate
                </CardTitle>
                <TrendingUp className="h-4 w-4 text-primary" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-primary">
                  +{growthRate}%
                </div>
                <p className="text-xs text-muted-foreground mt-1">
                  September to December
                </p>
              </CardContent>
            </Card>
          </div>

          <Card className="border-border/50 shadow-sm">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div className="space-y-1">
                  <CardTitle className="text-2xl">
                    Keyword Volume Comparison
                  </CardTitle>
                  <CardDescription>
                    Search volume trends across key terms (September vs December
                    2024)
                  </CardDescription>
                </div>
                <div className="flex items-center gap-2 rounded-lg border border-border/50 px-3 py-1.5">
                  <Search className="h-4 w-4 text-muted-foreground" />
                  <span className="text-sm font-medium">
                    {keywordData.length} Keywords
                  </span>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <ChartContainer
                config={{
                  september: {
                    label: "September",
                    color: "hsl(var(--chart-1))",
                  },
                  december: {
                    label: "December",
                    color: "hsl(var(--chart-2))",
                  },
                }}
                className="h-[500px] w-full"
              >
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={keywordData}
                    margin={{ top: 20, right: 30, left: 20, bottom: 60 }}
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="hsl(var(--border))"
                      opacity={0.3}
                    />
                    <XAxis
                      dataKey="keyword"
                      angle={-45}
                      textAnchor="end"
                      height={100}
                      tick={{
                        fill: "hsl(var(--muted-foreground))",
                        fontSize: 12,
                      }}
                    />
                    <YAxis
                      tick={{
                        fill: "hsl(var(--muted-foreground))",
                        fontSize: 12,
                      }}
                      tickFormatter={(value) => `${(value / 1000).toFixed(0)}k`}
                    />
                    <ChartTooltip
                      content={<ChartTooltipContent indicator="dot" />}
                      cursor={{ fill: "hsl(var(--muted))", opacity: 0.2 }}
                    />
                    <Legend
                      wrapperStyle={{
                        paddingTop: "20px",
                      }}
                      formatter={(value) => {
                        if (value === "september") return "September";
                        if (value === "december") return "December";
                        return value;
                      }}
                    />
                    <Bar
                      dataKey="september"
                      fill="var(--color-september)"
                      radius={[8, 8, 0, 0]}
                      name="September"
                    />
                    <Bar
                      dataKey="december"
                      fill="var(--color-december)"
                      radius={[8, 8, 0, 0]}
                      name="December"
                    />
                  </BarChart>
                </ResponsiveContainer>
              </ChartContainer>
            </CardContent>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            <Card className="border-border/50 shadow-sm">
              <CardHeader>
                <CardTitle className="text-lg">Top Performer</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {keywordData
                  .map((item) => ({
                    ...item,
                    growth:
                      item.september > 0 
                        ? ((item.december - item.september) / item.september) * 100
                        : 0,
                  }))
                  .sort((a, b) => b.growth - a.growth)
                  .slice(0, 3)
                  .map((item) => (
                    <div
                      key={item.keyword}
                      className="flex items-center justify-between"
                    >
                      <div className="space-y-0.5">
                        <p className="text-sm font-medium">{item.keyword}</p>
                        <p className="text-xs text-muted-foreground">
                          {item.september.toLocaleString()} →{" "}
                          {item.december.toLocaleString()}
                        </p>
                      </div>
                      <div className="flex items-center gap-1">
                        <TrendingUp className="h-3 w-3 text-primary" />
                        <span className="text-sm font-semibold text-primary">
                          +{item.growth.toFixed(1)}%
                        </span>
                      </div>
                    </div>
                  ))}
              </CardContent>
            </Card>

            <Card className="border-border/50 shadow-sm">
              <CardHeader>
                <CardTitle className="text-lg">Volume Distribution</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {keywordData.map((item) => {
                  const percentage = totalDecember > 0
                    ? ((item.december / totalDecember) * 100).toFixed(1)
                    : "0";
                  return (
                    <div key={item.keyword} className="space-y-1.5">
                      <div className="flex items-center justify-between text-sm">
                        <span className="font-medium">{item.keyword}</span>
                        <span className="text-muted-foreground">
                          {percentage}%
                        </span>
                      </div>
                      <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
                        <div
                          className="h-full rounded-full bg-primary transition-all"
                          style={{ width: `${percentage}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </Suspense>
  );
}
