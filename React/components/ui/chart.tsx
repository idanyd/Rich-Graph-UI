"use client"

import * as React from "react"

type ChartConfig = {
  [key: string]: {
    label: string
    color: string
  }
}

const ChartContext = React.createContext<ChartConfig | null>(null)

function useChart() {
  const context = React.useContext(ChartContext)
  if (!context) {
    throw new Error("useChart must be used within a ChartContainer")
  }
  return context
}

const ChartContainer = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement> & {
    config: ChartConfig
  }
>(({ config, children, className, ...props }, ref) => {
  const cssVars = Object.entries(config).reduce((acc, [key, value]) => {
    acc[`--color-${key}`] = value.color
    return acc
  }, {} as Record<string, string>)

  return (
    <ChartContext.Provider value={config}>
      <div ref={ref} className={className} style={cssVars} {...props}>
        {children}
      </div>
    </ChartContext.Provider>
  )
})
ChartContainer.displayName = "ChartContainer"

const ChartTooltip = ({ children }: { children: React.ReactNode }) => {
  return <>{children}</>
}

const ChartTooltipContent = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement> & {
    indicator?: "dot" | "line"
  }
>(({ className, indicator, ...props }, ref) => {
  return (
    <div
      ref={ref}
      className={`rounded-lg border bg-background p-2 shadow-md ${className || ""}`}
      {...props}
    />
  )
})
ChartTooltipContent.displayName = "ChartTooltipContent"

export { ChartContainer, ChartTooltip, ChartTooltipContent, useChart }
