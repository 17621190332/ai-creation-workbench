"use client";

import { useParams, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowLeft,
  Pencil,
  Play,
  Sparkles,
  Download,
  Package,
  Clock,
  Layers,
  Gamepad2,
  RefreshCw,
  ChevronRight,
  Box,
  CheckCircle2,
  XCircle,
  Loader2,
} from "lucide-react";
import Link from "next/link";
import { apiClient } from "@/lib/api-client";
import { cn, formatDate, formatRelativeTime } from "@/lib/utils";
import { LoadingSpinner } from "@/components/shared/loading-spinner";
import { ErrorBoundary } from "@/components/shared/error-boundary";
import type { GameProject, SceneNode, BuildRecord } from "@/types/api";

const gameTypeLabels: Record<string, string> = {
  "2d": "2D",
  "2.5d": "2.5D",
  "3d": "3D",
};

const genreLabels: Record<string, string> = {
  platformer: "平台跳跃",
  rpg: "角色扮演",
  puzzle: "解谜",
  action: "动作",
  shooter: "射击",
  strategy: "策略",
  simulation: "模拟",
  adventure: "冒险",
  sports: "体育",
  racing: "竞速",
};

const statusLabels: Record<string, { label: string; className: string }> = {
  draft: { label: "草稿", className: "bg-muted text-muted-foreground" },
  in_progress: {
    label: "进行中",
    className: "bg-amber-400/10 text-amber-400",
  },
  completed: {
    label: "已完成",
    className: "bg-emerald-400/10 text-emerald-400",
  },
  archived: {
    label: "已归档",
    className: "bg-muted text-muted-foreground",
  },
};

const buildStatusIcons: Record<string, typeof CheckCircle2> = {
  success: CheckCircle2,
  failed: XCircle,
  building: Loader2,
};

const buildStatusColors: Record<string, string> = {
  success: "text-emerald-400",
  failed: "text-destructive",
  building: "text-amber-400",
};

export default function ProjectDetailPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.projectId as string;

  const {
    data: project,
    isLoading,
    isError,
    refetch,
  } = useQuery({
    queryKey: ["project", projectId],
    queryFn: () => apiClient.get<GameProject>(`/projects/${projectId}`),
  });

  const { data: scenes } = useQuery({
    queryKey: ["project-scenes", projectId],
    queryFn: () =>
      apiClient.get<SceneNode[]>(`/projects/${projectId}/scenes`),
    enabled: !!project,
  });

  const { data: builds } = useQuery({
    queryKey: ["project-builds", projectId],
    queryFn: () =>
      apiClient.get<BuildRecord[]>(`/projects/${projectId}/builds`),
    enabled: !!project,
  });

  const status = project?.status ? statusLabels[project.status] : null;

  const quickActions = [
    {
      label: "编辑游戏",
      description: "打开场景编辑器",
      icon: Pencil,
      href: `/projects/${projectId}/edit`,
      gradient: "from-blue-500/10 to-cyan-500/10",
      iconColor: "text-blue-400",
    },
    {
      label: "预览游戏",
      description: "实时预览运行效果",
      icon: Play,
      href: `/projects/${projectId}/preview`,
      gradient: "from-emerald-500/10 to-teal-500/10",
      iconColor: "text-emerald-400",
    },
    {
      label: "AI生成资产",
      description: "使用AI创建游戏资源",
      icon: Sparkles,
      href: `/ai-chat?projectId=${projectId}`,
      gradient: "from-purple-500/10 to-pink-500/10",
      iconColor: "text-purple-400",
    },
    {
      label: "导出项目",
      description: "导出为可发布格式",
      icon: Download,
      href: "#",
      gradient: "from-orange-500/10 to-red-500/10",
      iconColor: "text-orange-400",
      onClick: () => {},
    },
  ];

  return (
    <ErrorBoundary onRetry={() => refetch()}>
      <div className="space-y-6">
        {/* 返回 */}
        <Link
          href="/projects"
          className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground transition-colors"
        >
          <ArrowLeft className="h-4 w-4" />
          返回项目列表
        </Link>

        {isLoading ? (
          <div className="flex items-center justify-center py-20">
            <LoadingSpinner size="lg" text="加载项目详情..." />
          </div>
        ) : isError || !project ? (
          <div className="flex flex-col items-center justify-center gap-4 py-20">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-destructive/10">
              <Gamepad2 className="h-6 w-6 text-destructive" />
            </div>
            <div className="text-center">
              <h3 className="text-sm font-semibold">加载失败</h3>
              <p className="mt-1 text-xs text-muted-foreground">
                无法获取项目详情
              </p>
            </div>
            <button
              onClick={() => refetch()}
              className="inline-flex items-center gap-2 rounded-lg bg-secondary px-4 py-2 text-sm font-medium text-secondary-foreground hover:bg-secondary/80 transition-colors"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              重试
            </button>
          </div>
        ) : (
          <>
            {/* 项目概览 */}
            <div className="rounded-xl border border-border bg-card p-6">
              <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
                <div className="flex items-start gap-4">
                  <div className="flex h-14 w-14 items-center justify-center rounded-xl bg-gradient-to-br from-primary/10 to-secondary/10">
                    <Gamepad2 className="h-7 w-7 text-primary" />
                  </div>
                  <div>
                    <h1 className="text-xl font-bold tracking-tight">
                      {project.title}
                    </h1>
                    {project.description && (
                      <p className="mt-1 text-sm text-muted-foreground max-w-lg">
                        {project.description}
                      </p>
                    )}
                    <div className="mt-3 flex flex-wrap items-center gap-2">
                      {status && (
                        <span
                          className={cn(
                            "inline-flex items-center rounded-md px-2 py-0.5 text-xs font-medium",
                            status.className
                          )}
                        >
                          {status.label}
                        </span>
                      )}
                      <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
                        <Gamepad2 className="h-3 w-3" />
                        {gameTypeLabels[project.gameType] || project.gameType}
                      </span>
                      <span className="text-xs text-muted-foreground">
                        {genreLabels[project.genre] || project.genre}
                      </span>
                    </div>
                    <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
                      <span className="inline-flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        创建于 {formatDate(project.createdAt)}
                      </span>
                      <span>
                        更新于 {formatRelativeTime(project.updatedAt)}
                      </span>
                    </div>
                  </div>
                </div>
                <Link
                  href={`/projects/${projectId}/edit`}
                  className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground shadow hover:bg-primary/90 transition-colors flex-shrink-0"
                >
                  <Pencil className="h-4 w-4" />
                  编辑游戏
                </Link>
              </div>
            </div>

            {/* 快速操作 */}
            <div>
              <h2 className="mb-4 text-sm font-semibold">快速操作</h2>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {quickActions.map((action) => (
                  <Link
                    key={action.label}
                    href={action.href}
                    onClick={(e) => {
                      if (action.onClick) {
                        e.preventDefault();
                        action.onClick();
                      }
                    }}
                    className={cn(
                      "group relative rounded-xl border border-border bg-card p-4 transition-all hover:border-primary/30 hover:shadow-md",
                      `bg-gradient-to-br ${action.gradient}`
                    )}
                  >
                    <div className="flex items-start justify-between">
                      <div
                        className={cn(
                          "flex h-9 w-9 items-center justify-center rounded-lg bg-background/80 backdrop-blur-sm",
                          action.iconColor
                        )}
                      >
                        <action.icon className="h-4.5 w-4.5" />
                      </div>
                      <ChevronRight className="h-4 w-4 text-muted-foreground opacity-0 transition-all group-hover:opacity-100" />
                    </div>
                    <div className="mt-3">
                      <h3 className="text-sm font-semibold">{action.label}</h3>
                      <p className="mt-0.5 text-xs text-muted-foreground">
                        {action.description}
                      </p>
                    </div>
                  </Link>
                ))}
              </div>
            </div>

            {/* 场景列表和构建记录 */}
            <div className="grid gap-6 lg:grid-cols-2">
              {/* 场景列表 */}
              <div className="rounded-xl border border-border bg-card">
                <div className="flex items-center justify-between p-4 border-b border-border">
                  <div className="flex items-center gap-2">
                    <Layers className="h-4 w-4 text-muted-foreground" />
                    <h3 className="text-sm font-semibold">场景列表</h3>
                  </div>
                  <span className="text-xs text-muted-foreground">
                    {scenes?.length || 0} 个场景
                  </span>
                </div>
                <div className="divide-y divide-border">
                  {!scenes?.length ? (
                    <div className="flex flex-col items-center justify-center gap-3 py-10">
                      <Box className="h-8 w-8 text-muted-foreground/30" />
                      <p className="text-xs text-muted-foreground">
                        暂无场景
                      </p>
                      <Link
                        href={`/projects/${projectId}/edit`}
                        className="text-xs text-primary hover:underline"
                      >
                        在编辑器中创建场景
                      </Link>
                    </div>
                  ) : (
                    scenes.map((scene) => (
                      <div
                        key={scene.id}
                        className="flex items-center gap-3 px-4 py-3 hover:bg-accent/50 transition-colors"
                      >
                        <Layers className="h-4 w-4 text-muted-foreground" />
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium truncate">
                            {scene.name}
                          </p>
                          <p className="text-xs text-muted-foreground">
                            {scene.type}
                            {scene.children?.length
                              ? ` · ${scene.children.length} 个子节点`
                              : ""}
                          </p>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>

              {/* 最近构建 */}
              <div className="rounded-xl border border-border bg-card">
                <div className="flex items-center justify-between p-4 border-b border-border">
                  <div className="flex items-center gap-2">
                    <Package className="h-4 w-4 text-muted-foreground" />
                    <h3 className="text-sm font-semibold">最近构建</h3>
                  </div>
                </div>
                <div className="divide-y divide-border">
                  {!builds?.length ? (
                    <div className="flex flex-col items-center justify-center gap-3 py-10">
                      <Package className="h-8 w-8 text-muted-foreground/30" />
                      <p className="text-xs text-muted-foreground">
                        暂无构建记录
                      </p>
                    </div>
                  ) : (
                    builds.slice(0, 5).map((build) => {
                      const StatusIcon =
                        buildStatusIcons[build.status] || CheckCircle2;
                      const colorClass =
                        buildStatusColors[build.status] || "text-muted-foreground";
                      return (
                        <div
                          key={build.id}
                          className="flex items-center gap-3 px-4 py-3 hover:bg-accent/50 transition-colors"
                        >
                          <StatusIcon
                            className={cn(
                              "h-4 w-4",
                              colorClass,
                              build.status === "building" && "animate-spin"
                            )}
                          />
                          <div className="flex-1 min-w-0">
                            <p className="text-sm font-medium">
                              {build.version}
                            </p>
                            <p className="text-xs text-muted-foreground">
                              {build.platform}
                              {build.duration
                                ? ` · ${build.duration}s`
                                : ""}
                            </p>
                          </div>
                          <span className="text-xs text-muted-foreground">
                            {formatRelativeTime(build.createdAt)}
                          </span>
                        </div>
                      );
                    })
                  )}
                </div>
              </div>
            </div>
          </>
        )}
      </div>
    </ErrorBoundary>
  );
}
