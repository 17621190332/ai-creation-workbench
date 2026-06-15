"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Plus,
  Search,
  SlidersHorizontal,
  FolderOpen,
  RefreshCw,
  Gamepad2,
} from "lucide-react";
import { apiClient } from "@/lib/api-client";
import { cn } from "@/lib/utils";
import { ProjectCard, type GameProject } from "@/components/project/project-card";
import { LoadingSpinner } from "@/components/shared/loading-spinner";
import { ErrorBoundary } from "@/components/shared/error-boundary";
import { EmptyState } from "@/components/shared/empty-state";
import { toast } from "sonner";

type GameType = "2d" | "2.5d" | "3d" | "";
type GameStatus = "draft" | "in_progress" | "completed" | "archived" | "";

export default function ProjectsPage() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [gameType, setGameType] = useState<GameType>("");
  const [status, setStatus] = useState<GameStatus>("");
  const [showFilters, setShowFilters] = useState(false);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["projects", { search, gameType, status }],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (search) params.set("search", search);
      if (gameType) params.set("gameType", gameType);
      if (status) params.set("status", status);
      const query = params.toString();
      const res = await apiClient.get<{ items: GameProject[]; total: number }>(
        `/projects${query ? `?${query}` : ""}`
      );
      return res;
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => apiClient.delete(`/projects/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects"] });
      toast.success("项目已删除");
    },
    onError: () => {
      toast.error("删除项目失败");
    },
  });

  const handleDelete = (id: string) => {
    if (window.confirm("确定要删除这个项目吗？此操作不可撤销。")) {
      deleteMutation.mutate(id);
    }
  };

  return (
    <ErrorBoundary onRetry={() => refetch()}>
      <div className="space-y-6">
        {/* 页面标题 */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">项目管理</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              管理你的游戏项目，创建、编辑和发布
            </p>
          </div>
          <button
            onClick={() => router.push("/projects/create")}
            className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground shadow hover:bg-primary/90 transition-colors"
          >
            <Plus className="h-4 w-4" />
            创建新项目
          </button>
        </div>

        {/* 搜索和筛选 */}
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="按标题搜索项目..."
              className="flex h-10 w-full rounded-xl border border-input bg-background pl-10 pr-4 text-sm ring-offset-background placeholder:text-muted-foreground/60 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
            />
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowFilters(!showFilters)}
              className={cn(
                "inline-flex items-center gap-2 rounded-lg border border-input px-3 py-2 text-sm transition-colors",
                showFilters
                  ? "bg-primary/10 border-primary/30 text-primary"
                  : "text-muted-foreground hover:bg-accent hover:text-accent-foreground"
              )}
            >
              <SlidersHorizontal className="h-4 w-4" />
              筛选
              {(gameType || status) && (
                <span className="flex h-5 w-5 items-center justify-center rounded-full bg-primary text-[10px] text-primary-foreground">
                  {[gameType, status].filter(Boolean).length}
                </span>
              )}
            </button>
            <button
              onClick={() => refetch()}
              className="inline-flex items-center justify-center rounded-lg border border-input p-2 text-muted-foreground hover:bg-accent hover:text-accent-foreground transition-colors"
              title="刷新"
            >
              <RefreshCw className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* 筛选器 */}
        {showFilters && (
          <div className="flex flex-wrap items-center gap-3 rounded-xl border border-border bg-card p-4">
            <div className="flex items-center gap-2">
              <span className="text-xs text-muted-foreground">游戏类型:</span>
              <select
                value={gameType}
                onChange={(e) => setGameType(e.target.value as GameType)}
                className="rounded-lg border border-input bg-background px-3 py-1.5 text-xs outline-none focus:ring-2 focus:ring-ring"
              >
                <option value="">全部</option>
                <option value="2d">2D</option>
                <option value="2.5d">2.5D</option>
                <option value="3d">3D</option>
              </select>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs text-muted-foreground">状态:</span>
              <select
                value={status}
                onChange={(e) => setStatus(e.target.value as GameStatus)}
                className="rounded-lg border border-input bg-background px-3 py-1.5 text-xs outline-none focus:ring-2 focus:ring-ring"
              >
                <option value="">全部</option>
                <option value="draft">草稿</option>
                <option value="in_progress">进行中</option>
                <option value="completed">已完成</option>
                <option value="archived">已归档</option>
              </select>
            </div>
            {(gameType || status) && (
              <button
                onClick={() => {
                  setGameType("");
                  setStatus("");
                }}
                className="text-xs text-muted-foreground hover:text-foreground transition-colors"
              >
                清除筛选
              </button>
            )}
          </div>
        )}

        {/* 项目列表 */}
        {isLoading ? (
          <div className="flex items-center justify-center py-20">
            <LoadingSpinner size="lg" text="加载项目中..." />
          </div>
        ) : isError ? (
          <div className="flex flex-col items-center justify-center gap-4 py-20">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-destructive/10">
              <Gamepad2 className="h-6 w-6 text-destructive" />
            </div>
            <div className="text-center">
              <h3 className="text-sm font-semibold">加载失败</h3>
              <p className="mt-1 text-xs text-muted-foreground">
                无法获取项目列表，请检查网络连接后重试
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
        ) : !data?.items?.length ? (
          <EmptyState
            icon={FolderOpen}
            title="还没有项目"
            description="创建你的第一个游戏项目，开始你的创作之旅"
            action={{
              label: "创建新项目",
              onClick: () => router.push("/projects/create"),
            }}
          />
        ) : (
          <>
            <div className="flex items-center justify-between">
              <p className="text-xs text-muted-foreground">
                共 {data.total} 个项目
              </p>
            </div>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {data.items.map((project) => (
                <ProjectCard
                  key={project.id}
                  project={project}
                  onDelete={handleDelete}
                />
              ))}
            </div>
          </>
        )}
      </div>
    </ErrorBoundary>
  );
}
