"use client";

import {
  Sparkles,
  TrendingUp,
  Clock,
  CheckCircle2,
  FileText,
  Image,
  Video,
  Music,
  ArrowRight,
  Plus,
  Zap,
  Wand2,
} from "lucide-react";
import Link from "next/link";
import { cn } from "@/lib/utils";

const stats = [
  {
    label: "总项目数",
    value: "24",
    change: "+12%",
    icon: FileText,
    color: "text-blue-400",
    bgColor: "bg-blue-400/10",
  },
  {
    label: "本月创作",
    value: "8",
    change: "+25%",
    icon: TrendingUp,
    color: "text-emerald-400",
    bgColor: "bg-emerald-400/10",
  },
  {
    label: "进行中",
    value: "3",
    change: "活跃",
    icon: Clock,
    color: "text-amber-400",
    bgColor: "bg-amber-400/10",
  },
  {
    label: "已完成",
    value: "18",
    change: "75%",
    icon: CheckCircle2,
    color: "text-purple-400",
    bgColor: "bg-purple-400/10",
  },
];

const recentProjects = [
  {
    id: "1",
    title: "产品发布会演讲稿",
    type: "text",
    icon: FileText,
    updatedAt: "2小时前",
    status: "draft",
  },
  {
    id: "2",
    title: "品牌宣传海报设计",
    type: "image",
    icon: Image,
    updatedAt: "5小时前",
    status: "generating",
  },
  {
    id: "3",
    title: "产品演示视频",
    type: "video",
    icon: Video,
    updatedAt: "昨天",
    status: "completed",
  },
  {
    id: "4",
    title: "背景音乐创作",
    type: "audio",
    icon: Music,
    updatedAt: "2天前",
    status: "completed",
  },
];

const quickActions = [
  {
    label: "文本创作",
    description: "智能写作、改写、翻译",
    icon: FileText,
    href: "/dashboard/text",
    gradient: "from-blue-500/10 to-cyan-500/10",
  },
  {
    label: "图像生成",
    description: "AI绘图、图片编辑",
    icon: Image,
    href: "/dashboard/image",
    gradient: "from-purple-500/10 to-pink-500/10",
  },
  {
    label: "视频创作",
    description: "视频生成与编辑",
    icon: Video,
    href: "/dashboard/video",
    gradient: "from-orange-500/10 to-red-500/10",
  },
  {
    label: "音频处理",
    description: "音乐、配音、音效",
    icon: Music,
    href: "/dashboard/audio",
    gradient: "from-emerald-500/10 to-teal-500/10",
  },
];

export default function DashboardPage() {
  return (
    <div className="space-y-8">
      {/* 欢迎区域 */}
      <div className="rounded-xl border border-border bg-gradient-to-br from-primary/5 via-background to-secondary/10 p-6 lg:p-8">
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <Sparkles className="h-5 w-5 text-primary" />
              <span className="text-sm font-medium text-muted-foreground">
                下午好
              </span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight lg:text-3xl">
              欢迎使用 AI 创作工作台
            </h1>
            <p className="mt-2 text-muted-foreground max-w-lg">
              使用人工智能技术，轻松创作高质量的文本、图像、视频和音频内容。选择下方工具开始创作吧。
            </p>
            <div className="mt-4 flex items-center gap-3">
              <Link
                href="/dashboard/text"
                className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground shadow hover:bg-primary/90 transition-colors"
              >
                <Wand2 className="h-4 w-4" />
                开始创作
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                href="/dashboard/workshop"
                className="inline-flex items-center gap-2 rounded-lg border border-border px-4 py-2 text-sm font-medium hover:bg-accent transition-colors"
              >
                <Zap className="h-4 w-4" />
                创意工坊
              </Link>
            </div>
          </div>

          {/* 装饰元素 */}
          <div className="hidden lg:block">
            <div className="relative">
              <div className="h-24 w-24 rounded-full bg-gradient-to-br from-primary/20 to-secondary/20 animate-pulse" />
              <div className="absolute inset-4 rounded-full bg-gradient-to-br from-primary/10 to-secondary/10" />
              <Sparkles className="absolute right-0 top-0 h-6 w-6 text-primary" />
            </div>
          </div>
        </div>
      </div>

      {/* 统计卡片 */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <div
            key={stat.label}
            className="rounded-xl border border-border bg-card p-5 transition-all hover:border-primary/20 hover:shadow-sm"
          >
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">
                {stat.label}
              </span>
              <div className={cn("rounded-lg p-2", stat.bgColor)}>
                <stat.icon className={cn("h-4 w-4", stat.color)} />
              </div>
            </div>
            <div className="mt-3 flex items-baseline gap-2">
              <span className="text-2xl font-bold tracking-tight">
                {stat.value}
              </span>
              <span className="text-xs font-medium text-emerald-400">
                {stat.change}
              </span>
            </div>
          </div>
        ))}
      </div>

      {/* 快速操作 */}
      <div>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold tracking-tight">快速操作</h2>
          <Link
            href="/dashboard/workshop"
            className="text-sm text-muted-foreground hover:text-foreground transition-colors"
          >
            查看全部
          </Link>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {quickActions.map((action) => (
            <Link
              key={action.label}
              href={action.href}
              className={cn(
                "group relative rounded-xl border border-border bg-card p-5 transition-all hover:border-primary/30 hover:shadow-md",
                `bg-gradient-to-br ${action.gradient}`
              )}
            >
              <div className="flex items-start justify-between">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-background/80 backdrop-blur-sm">
                  <action.icon className="h-5 w-5 text-foreground" />
                </div>
                <Plus className="h-4 w-4 text-muted-foreground opacity-0 transition-all group-hover:opacity-100" />
              </div>
              <div className="mt-4">
                <h3 className="font-semibold">{action.label}</h3>
                <p className="mt-1 text-xs text-muted-foreground">
                  {action.description}
                </p>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* 最近项目 */}
      <div>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold tracking-tight">最近项目</h2>
          <Link
            href="/dashboard/projects"
            className="text-sm text-muted-foreground hover:text-foreground transition-colors"
          >
            查看全部
          </Link>
        </div>
        <div className="rounded-xl border border-border">
          {recentProjects.map((project, index) => (
            <Link
              key={project.id}
              href={`/dashboard/projects/${project.id}`}
              className={cn(
                "flex items-center gap-4 p-4 transition-colors hover:bg-accent/50",
                index !== recentProjects.length - 1 && "border-b border-border"
              )}
            >
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-secondary">
                <project.icon className="h-5 w-5 text-muted-foreground" />
              </div>
              <div className="flex-1 min-w-0">
                <h3 className="font-medium truncate">{project.title}</h3>
                <p className="text-xs text-muted-foreground">
                  {project.updatedAt}
                </p>
              </div>
              <div>
                <span
                  className={cn(
                    "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium",
                    project.status === "completed" &&
                      "bg-emerald-400/10 text-emerald-400",
                    project.status === "generating" &&
                      "bg-amber-400/10 text-amber-400",
                    project.status === "draft" &&
                      "bg-muted text-muted-foreground"
                  )}
                >
                  {project.status === "completed" && "已完成"}
                  {project.status === "generating" && "生成中"}
                  {project.status === "draft" && "草稿"}
                </span>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
