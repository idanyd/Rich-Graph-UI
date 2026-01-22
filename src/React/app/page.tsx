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
  const [selectedDirection, setselectedDirection] = useState("Downwards"); // September
  const [postCounts, setPostCounts] = useState({
    september: 0,
    october: 0,
    november: 0,
    december: 0,
    total: 0,
  });
  const [sortConfig, setSortConfig] = useState<{
    key: "term" | "september" | "december" | "growth";
    direction: "asc" | "desc";
  } | null>(null);

  const months = [
    { value: 9, label: "Downwards" },
    { value: 12, label: "Upwards" },
  ];

  const getMonthName = (month: number) => {
    return months.find((m) => m.value === month)?.label || "Unknown";
  };

  const handleSort = (key: "term" | "september" | "december" | "growth") => {
    setSortConfig((prevConfig) => ({
      key,
      direction:
        prevConfig?.key === key && prevConfig.direction === "asc"
          ? "desc"
          : "asc",
    }));
  };

  const getSortedData = () => {
    const dataWithGrowth = keywordData.map((item) => ({
      ...item,
      growth:
        item.september > 0
          ? ((item.december - item.september) / item.september) * 100
          : 0,
    }));

    if (!sortConfig) return dataWithGrowth;

    const sorted = [...dataWithGrowth].sort((a, b) => {
      let aValue: number | string = 0;
      let bValue: number | string = 0;

      if (sortConfig.key === "term") {
        aValue = a.keyword;
        bValue = b.keyword;
      } else if (sortConfig.key === "september") {
        aValue = a.september;
        bValue = b.september;
      } else if (sortConfig.key === "december") {
        aValue = a.december;
        bValue = b.december;
      } else if (sortConfig.key === "growth") {
        aValue = a.growth;
        bValue = b.growth;
      }

      if (typeof aValue === "string" && typeof bValue === "string") {
        return sortConfig.direction === "asc"
          ? aValue.localeCompare(bValue)
          : bValue.localeCompare(aValue);
      }

      return sortConfig.direction === "asc"
        ? (aValue as number) - (bValue as number)
        : (bValue as number) - (aValue as number);
    });

    return sorted;
  };

  const analyzeTrends = async () => {
    setAnalyzingTrends(true);
    setError(null);
    try {
      const response = await fetch(
        `http://localhost:8000/api/analyze?num_trends=${topN}&direction=${selectedDirection}`,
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
        `http://localhost:8000/api/trends?num_trends=${topN}&direction=${selectedDirection}`,
      );
      if (!response.ok) throw new Error("Failed to fetch trends");
      const data: TrendsData = await response.json();
      // Use downwards if month is 9, otherwise use upwards
      const apiData = data.trends.map((t) => ({
        keyword: t.term,
        september: t.sep_score,
        october: t.oct_score,
        november: t.nov_score,
        december: t.dec_score,
      }));
      setKeywordData(apiData);
      setDataSource("api");

      // Fetch post counts
      const countsResponse = await fetch(
        "http://localhost:8000/api/post-counts",
      );
      if (countsResponse.ok) {
        const counts = await countsResponse.json();
        setPostCounts(counts);
      }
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
                  Direction:
                </label>
                <select
                  id="month"
                  value={selectedDirection}
                  onChange={(e) =>
                    setselectedDirection(parseInt(e.target.value))
                  }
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
                  Number of Trends:
                </label>
                <input
                  id="topN"
                  type="number"
                  min="1"
                  max={keywordData.length}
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

          <div className="grid gap-4 md:grid-cols-2">
            <Card className="border-border/50 shadow-sm">
              <CardHeader>
                <CardTitle className="text-lg">Post Volume Summary</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div>
                    <span className="text-sm text-muted-foreground">
                      Total Posts:
                    </span>
                    <div className="text-2xl font-bold">
                      {postCounts.total.toLocaleString()}
                    </div>
                  </div>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-2 border-t">
                    <div>
                      <p className="text-xs text-muted-foreground">September</p>
                      <p className="text-lg font-semibold">
                        {postCounts.september.toLocaleString()}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground">October</p>
                      <p className="text-lg font-semibold">
                        {postCounts.october.toLocaleString()}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground">November</p>
                      <p className="text-lg font-semibold">
                        {postCounts.november.toLocaleString()}
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-muted-foreground">December</p>
                      <p className="text-lg font-semibold">
                        {postCounts.december.toLocaleString()}
                      </p>
                    </div>
                  </div>
                </div>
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

          <div className="grid gap-4 md:grid-cols-2">
            <Card className="border-border/50 shadow-sm md:col-span-2">
              <CardHeader>
                <CardTitle className="text-lg">Trends</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b border-border">
                        <th className="px-4 py-3 text-left font-semibold">
                          <button
                            onClick={() => handleSort("term")}
                            className="flex items-center gap-2 hover:text-primary"
                          >
                            Term
                            {sortConfig?.key === "term" && (
                              <span>
                                {sortConfig.direction === "asc" ? "↑" : "↓"}
                              </span>
                            )}
                          </button>
                        </th>
                        <th className="px-4 py-3 text-left font-semibold">
                          <button
                            onClick={() => handleSort("september")}
                            className="flex items-center gap-2 hover:text-primary"
                          >
                            Value 1
                            {sortConfig?.key === "september" && (
                              <span>
                                {sortConfig.direction === "asc" ? "↑" : "↓"}
                              </span>
                            )}
                          </button>
                        </th>
                        <th className="px-4 py-3 text-left font-semibold">
                          <button
                            onClick={() => handleSort("december")}
                            className="flex items-center gap-2 hover:text-primary"
                          >
                            Value 2
                            {sortConfig?.key === "december" && (
                              <span>
                                {sortConfig.direction === "asc" ? "↑" : "↓"}
                              </span>
                            )}
                          </button>
                        </th>
                        <th className="px-4 py-3 text-left font-semibold">
                          <button
                            onClick={() => handleSort("growth")}
                            className="flex items-center gap-2 hover:text-primary"
                          >
                            % Change
                            {sortConfig?.key === "growth" && (
                              <span>
                                {sortConfig.direction === "asc" ? "↑" : "↓"}
                              </span>
                            )}
                          </button>
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {getSortedData().map((item) => (
                        <tr
                          key={item.keyword}
                          className="border-b border-border/50 hover:bg-muted/50"
                        >
                          <td className="px-4 py-3">{item.keyword}</td>
                          <td className="px-4 py-3">
                            {item.september.toLocaleString()}
                          </td>
                          <td className="px-4 py-3">
                            {item.december.toLocaleString()}
                          </td>
                          <td className="px-4 py-3">
                            <span
                              className={
                                item.growth >= 0
                                  ? "text-green-600 font-semibold"
                                  : "text-red-600 font-semibold"
                              }
                            >
                              {item.growth >= 0 ? "+" : ""}
                              {item.growth.toFixed(1)}%
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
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
                    {getMonthName(selectedDirection)} 2025)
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
                      type="number"
                      width={60}
                      tick={{ fill: "#6b7280", fontSize: 12 }}
                      tickFormatter={(value) => value.toLocaleString()}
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
        </div>
      </div>
    </Suspense>
  );
}
