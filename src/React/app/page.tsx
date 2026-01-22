"use client";

import {
  Bar,
  BarChart,
  XAxis,
  YAxis,
  CartesianGrid,
  ResponsiveContainer,
  Legend,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  TrendingUp,
  Search,
  BarChart3,
  Calendar,
  RefreshCw,
} from "lucide-react";
import { Suspense, useState } from "react";
import Loading from "./loading";

interface Trend {
  term: string;
  sep_score: number;
  oct_score: number;
  nov_score: number;
  dec_score: number;
  diff: number;
}

interface TrendsData {
  trends: Trend[];
}

const staticKeywordData = [
  {
    keyword: "AI Tools",
    september: 45000,
    october: 52000,
    november: 61000,
    december: 67000,
  },
  {
    keyword: "Web Design",
    september: 32000,
    october: 34000,
    november: 36000,
    december: 38000,
  },
  {
    keyword: "Marketing",
    september: 28000,
    october: 33000,
    november: 37000,
    december: 41000,
  },
  {
    keyword: "Analytics",
    september: 35000,
    october: 41000,
    november: 47000,
    december: 52000,
  },
  {
    keyword: "SEO",
    september: 41000,
    october: 43000,
    november: 46000,
    december: 48000,
  },
  {
    keyword: "Cloud",
    september: 38000,
    october: 45000,
    november: 50000,
    december: 55000,
  },
];

export default function TrendAnalysisDashboard() {
  const [keywordData, setKeywordData] = useState(staticKeywordData);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dataSource, setDataSource] = useState<"static" | "api">("static");
  const [topN, setTopN] = useState(10);
  const [analyzingTrends, setAnalyzingTrends] = useState(false);
  const [selectedMonth, setSelectedMonth] = useState(9); // September

  const months = [
    { value: 9, label: "September" },
    { value: 12, label: "December" },
  ];

  const getMonthName = (month: number) => {
    return months.find((m) => m.value === month)?.label || "Unknown";
  };

  const analyzeTrends = async () => {
    setAnalyzingTrends(true);
    setError(null);
    try {
      const response = await fetch(
        `http://localhost:8000/api/analyze?top_n=${topN}&month=${selectedMonth}`,
        { method: "POST" },
      );
      if (!response.ok) throw new Error("Failed to analyze trends");
      // Analysis completed successfully, no data display needed
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setAnalyzingTrends(false);
    }
  };

  const fetchTrends = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(
        `http://localhost:8000/api/trends?top_n=${topN}&month=${selectedMonth}`,
      );
      if (!response.ok) throw new Error("Failed to fetch trends");
      const data: TrendsData = await response.json();
      // Use september_high if month is 9, otherwise use december_high
      const apiData = data.trends.map((t) => ({
        keyword: t.term,
        september: t.sep_score * 10000,
        october: t.oct_score * 10000,
        november: t.nov_score * 10000,
        december: t.dec_score * 10000,
      }));
      setKeywordData(apiData);
      setDataSource("api");
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  const totalSeptember = keywordData.reduce(
    (sum, item) => sum + item.september,
    0,
  );
  const totalDecember = keywordData.reduce(
    (sum, item) => sum + item.december,
    0,
  );
  const growthRate =
    totalSeptember > 0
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
            <div className="flex items-center gap-3 flex-wrap">
              <div className="flex items-center gap-2">
                <label htmlFor="month" className="text-sm font-medium">
                  Month:
                </label>
                <select
                  id="month"
                  value={selectedMonth}
                  onChange={(e) => setSelectedMonth(parseInt(e.target.value))}
                  className="rounded-lg border border-border bg-background px-3 py-2 text-sm"
                >
                  {months.map((m) => (
                    <option key={m.value} value={m.value}>
                      {m.label}
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex items-center gap-2">
                <label htmlFor="topN" className="text-sm font-medium">
                  Top N:
                </label>
                <input
                  id="topN"
                  type="number"
                  min="1"
                  max="100"
                  value={topN}
                  onChange={(e) =>
                    setTopN(Math.max(1, parseInt(e.target.value) || 10))
                  }
                  className="w-16 rounded-lg border border-border bg-background px-2 py-2 text-sm"
                />
              </div>
              <button
                onClick={analyzeTrends}
                disabled={analyzingTrends || loading}
                className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-primary-foreground hover:bg-primary/90 disabled:opacity-50"
              >
                <RefreshCw
                  className={`h-4 w-4 ${analyzingTrends ? "animate-spin" : ""}`}
                />
                {analyzingTrends ? "Analyzing..." : "Analyze Trends"}
              </button>
              <button
                onClick={fetchTrends}
                disabled={loading || analyzingTrends}
                className="flex items-center gap-2 rounded-lg bg-secondary px-4 py-2 text-secondary-foreground hover:bg-secondary/90 disabled:opacity-50"
              >
                <RefreshCw
                  className={`h-4 w-4 ${loading ? "animate-spin" : ""}`}
                />
                {loading ? "Fetching..." : "Get Trends"}
              </button>
            </div>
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
                  Total {getMonthName(selectedMonth)} Volume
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
                  Total Other Month Volume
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
                  {getMonthName(selectedMonth)}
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
                    Search volume trends across key terms (
                    {getMonthName(selectedMonth)} 2025)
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
              <div className="h-[500px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={keywordData}
                    margin={{ top: 20, right: 30, left: 20, bottom: 60 }}
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="#e5e7eb"
                      opacity={0.3}
                    />
                    <XAxis
                      dataKey="keyword"
                      angle={-45}
                      textAnchor="end"
                      height={100}
                      tick={{ fill: "#6b7280", fontSize: 12 }}
                    />
                    <YAxis
                      tick={{ fill: "#6b7280", fontSize: 12 }}
                      tickFormatter={(value) => `${(value / 1000).toFixed(0)}k`}
                    />
                    <Tooltip />
                    <Legend wrapperStyle={{ paddingTop: "20px" }} />
                    <Bar
                      dataKey="september"
                      fill="#3b82f6"
                      radius={[8, 8, 0, 0]}
                      name="September"
                    />
                    <Bar
                      dataKey="october"
                      fill="#f59e0b"
                      radius={[8, 8, 0, 0]}
                      name="October"
                    />
                    <Bar
                      dataKey="november"
                      fill="#ec4899"
                      radius={[8, 8, 0, 0]}
                      name="November"
                    />
                    <Bar
                      dataKey="december"
                      fill="#22c55e"
                      radius={[8, 8, 0, 0]}
                      name="December"
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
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
                        ? ((item.december - item.september) / item.september) *
                          100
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
              <CardContent>
                {(() => {
                  // Calculate percentages and group items under 5% as "Others"
                  const distributionData = keywordData.map((item) => ({
                    name: item.keyword,
                    value:
                      totalDecember > 0
                        ? parseFloat(
                            ((item.december / totalDecember) * 100).toFixed(1),
                          )
                        : 0,
                  }));

                  // Separate items >= 5% and those < 5%
                  const major = distributionData.filter((d) => d.value >= 5);
                  const minor = distributionData.filter((d) => d.value < 5);

                  // Calculate "Others" sum
                  const othersValue = minor.reduce(
                    (sum, d) => sum + d.value,
                    0,
                  );

                  // Create final data for pie chart
                  const pieData = [
                    ...major,
                    ...(othersValue > 0
                      ? [{ name: "Others", value: othersValue }]
                      : []),
                  ];

                  // Color palette
                  const colors = [
                    "#3b82f6",
                    "#f59e0b",
                    "#ec4899",
                    "#22c55e",
                    "#8b5cf6",
                    "#06b6d4",
                    "#84cc16",
                    "#f97316",
                    "#ef4444",
                    "#6b7280",
                  ];

                  return (
                    <div className="h-[400px] w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={pieData}
                            cx="50%"
                            cy="50%"
                            labelLine={false}
                            label={({ name, value }) =>
                              `${name}: ${value.toFixed(1)}%`
                            }
                            outerRadius={120}
                            fill="#8884d8"
                            dataKey="value"
                          >
                            {pieData.map((entry, index) => (
                              <Cell
                                key={`cell-${index}`}
                                fill={colors[index % colors.length]}
                              />
                            ))}
                          </Pie>
                          <Tooltip
                            formatter={(value) =>
                              `${(value as number).toFixed(1)}%`
                            }
                          />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  );
                })()}
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </Suspense>
  );
}
