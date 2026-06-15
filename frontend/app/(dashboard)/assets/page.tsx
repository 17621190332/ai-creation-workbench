"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Upload,
  Search,
  Image,
  Film,
  Music,
  Box,
  Download,
  Trash2,
  Eye,
  Grid3X3,
  List,
  SlidersHorizontal,
  RefreshCw,
  FileImage,
  FileAudio,
  FileVideo,
  Package,
} from "lucide-react";
import { apiClient } from "@/lib/api-client";
import { cn, formatRelativeTime, formatDate } from "@/lib/utils";
import { LoadingSpinner } from "@/components/shared/loading-spinner";
import { ErrorBoundary } from "@/components/shared/error-boundary";
import { EmptyState } from "@/components/shared/empty-state";
import { toast } from "sonner";
import type { GameAsset } from "@/types/api";

type AssetTypeFilter = "all" | "image" | "sprite" | "texture" | "audio" | "3d_model";
type ViewMode = "grid" | "list";

const typeConfig: Record<
  string,
  { label: string; icon: typeof Image; color: string }
> = {
  all: { label: "全部", icon: Package, color: "text-muted-foreground" },
  image: { label: "图片", icon: FileImage, color: "text-blue-400" },
  sprite: { label: "精灵", icon: Image, color: "text-purple-400" },
  texture: { label: "纹理", icon: Grid3X3, color: "text-amber-400" },
  audio: { label: "音频", icon: FileAudio, color: "text-emerald-400" },
  "3d_model": { label: "3D模型", icon: Box, color: "text-orange-400" },
};

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function AssetsPage() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [typeFilter, setTypeFilter] = useState<AssetTypeFilter>("all");
  const [viewMode, setViewMode] = useState<ViewMode>("grid");
  const [previewAsset, setPreviewAsset] = useState<GameAsset | null>(null);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["assets", { search, type: typeFilter }],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (search) params.set("search", search);
      if (typeFilter !== "all") params.set("type", typeFilter);
      const query = params.toString();
      const res = await apiClient.get<{ items: GameAsset[]; total: number }>(
        `/assets${query ? `?${query}` : ""}`
      );
      return res;
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => apiClient.delete(`/assets/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["assets"] });
      toast.success("资产已删除");
    },
    onError: () => {
      toast.error("删除失败");
    },
  });

  const handleDelete = (id: string) => {
    if (window.confirm("确定要删除这个资产吗？")) {
      deleteMutation.mutate(id);
    }
  };

  const handleUpload = () => {
    // 触发文件上传
    const input = document.createElement("input");
    input.type = "file";
    input.multiple = true;
    input.accept = "image/*,audio/*,.glb,.gltf,.fbx,.obj";
    input.onchange = async (e) => {
      const files = (e.target as HTMLInputElement).files;
      if (!files?.length) return;

      const formData = new FormData();
      Array.from(files).forEach((file) => formData.append("files", file));

      try {
        await apiClient.post("/assets/upload", formData, {
          headers: { "Content-Type": "multipart/form-data" } as Record<string, string>,
        });
        queryClient.invalidateQueries({ queryKey: ["assets"] });
        toast.success(`已上传 ${files.length} 个文件`);
      } catch {
        toast.error("上传失败");
      }
    };
    input.click();
  };

  return (
    <ErrorBoundary onRetry={() => refetch()}>
      <div className="space-y-6">
        {/* 页面标题 */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">资产库</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              管理游戏项目的图片、精灵、纹理、音频和3D模型
            </p>
          </div>
          <button
            onClick={handleUpload}
            className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground shadow hover:bg-primary/90 transition-colors"
          >
            <Upload className="h-4 w-4" />
            上传资产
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
              placeholder="搜索资产..."
              className="flex h-10 w-full rounded-xl border border-input bg-background pl-10 pr-4 text-sm ring-offset-background placeholder:text-muted-foreground/60 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
            />
          </div>
          <div className="flex items-center gap-2">
            {/* 视图切换 */}
            <div className="flex rounded-lg border border-input p-0.5">
              <button
                onClick={() => setViewMode("grid")}
                className={cn(
                  "rounded-md p-1.5 transition-colors",
                  viewMode === "grid"
                    ? "bg-accent text-accent-foreground"
                    : "text-muted-foreground hover:text-foreground"
                )}
              >
                <Grid3X3 className="h-3.5 w-3.5" />
              </button>
              <button
                onClick={() => setViewMode("list")}
                className={cn(
                  "rounded-md p-1.5 transition-colors",
                  viewMode === "list"
                    ? "bg-accent text-accent-foreground"
                    : "text-muted-foreground hover:text-foreground"
                )}
              >
                <List className="h-3.5 w-3.5" />
              </button>
            </div>
            <button
              onClick={() => refetch()}
              className="inline-flex items-center justify-center rounded-lg border border-input p-2 text-muted-foreground hover:bg-accent hover:text-accent-foreground transition-colors"
              title="刷新"
            >
              <RefreshCw className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* 类型筛选 */}
        <div className="flex items-center gap-1.5 flex-wrap">
          {Object.entries(typeConfig).map(([key, config]) => (
            <button
              key={key}
              onClick={() => setTypeFilter(key as AssetTypeFilter)}
              className={cn(
                "inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition-colors",
                typeFilter === key
                  ? "bg-primary/10 text-primary border border-primary/30"
                  : "text-muted-foreground hover:bg-accent hover:text-accent-foreground border border-transparent"
              )}
            >
              <config.icon className={cn("h-3.5 w-3.5", config.color)} />
              {config.label}
            </button>
          ))}
        </div>

        {/* 资产列表 */}
        {isLoading ? (
          <div className="flex items-center justify-center py-20">
            <LoadingSpinner size="lg" text="加载资产中..." />
          </div>
        ) : isError ? (
          <div className="flex flex-col items-center justify-center gap-4 py-20">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-destructive/10">
              <Image className="h-6 w-6 text-destructive" />
            </div>
            <p className="text-sm text-muted-foreground">加载资产失败</p>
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
            icon={Image}
            title="还没有资产"
            description="上传你的游戏素材，包括图片、精灵、纹理、音频和3D模型"
            action={{
              label: "上传资产",
              onClick: handleUpload,
            }}
          />
        ) : (
          <>
            <div className="flex items-center justify-between">
              <p className="text-xs text-muted-foreground">
                共 {data.total} 个资产
              </p>
            </div>

            {viewMode === "grid" ? (
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 2xl:grid-cols-5">
                {data.items.map((asset) => (
                  <AssetCard
                    key={asset.id}
                    asset={asset}
                    onPreview={() => setPreviewAsset(asset)}
                    onDelete={() => handleDelete(asset.id)}
                  />
                ))}
              </div>
            ) : (
              <div className="rounded-xl border border-border divide-y divide-border">
                {data.items.map((asset) => (
                  <AssetRow
                    key={asset.id}
                    asset={asset}
                    onPreview={() => setPreviewAsset(asset)}
                    onDelete={() => handleDelete(asset.id)}
                  />
                ))}
              </div>
            )}
          </>
        )}

        {/* 预览弹窗 */}
        {previewAsset && (
          <AssetPreview
            asset={previewAsset}
            onClose={() => setPreviewAsset(null)}
          />
        )}
      </div>
    </ErrorBoundary>
  );
}

/* ======== 资产卡片 ======== */

function AssetCard({
  asset,
  onPreview,
  onDelete,
}: {
  asset: GameAsset;
  onPreview: () => void;
  onDelete: () => void;
}) {
  const typeInfo = typeConfig[asset.type] ?? typeConfig.image!;

  return (
    <div className="group relative rounded-xl border border-border bg-card transition-all hover:border-primary/30 hover:shadow-md">
      {/* 缩略图 */}
      <div className="aspect-square rounded-t-xl bg-muted/30 flex items-center justify-center overflow-hidden">
        {asset.thumbnailUrl ? (
          <img
            src={asset.thumbnailUrl}
            alt={asset.name}
            className="h-full w-full object-cover"
          />
        ) : (
          <typeInfo.icon className={cn("h-10 w-10", typeInfo.color, "opacity-30")} />
        )}

        {/* 悬浮操作 */}
        <div className="absolute inset-0 flex items-center justify-center gap-2 bg-background/60 opacity-0 backdrop-blur-sm transition-opacity group-hover:opacity-100 rounded-t-xl">
          <button
            onClick={(e) => {
              e.stopPropagation();
              onPreview();
            }}
            className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 transition-colors"
            title="预览"
          >
            <Eye className="h-4 w-4" />
          </button>
          <button
            onClick={(e) => {
              e.stopPropagation();
              onDelete();
            }}
            className="flex h-8 w-8 items-center justify-center rounded-lg bg-destructive text-destructive-foreground hover:bg-destructive/90 transition-colors"
            title="删除"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>

        {/* 类型标签 */}
        <span className="absolute left-2 top-2 inline-flex items-center rounded-md bg-background/80 backdrop-blur-sm px-1.5 py-0.5 text-[10px] font-medium text-foreground border border-border/50">
          {typeInfo.label}
        </span>
      </div>

      {/* 信息 */}
      <div className="p-3">
        <h3 className="text-sm font-medium truncate">{asset.name}</h3>
        <div className="mt-1 flex items-center justify-between text-[10px] text-muted-foreground">
          <span>{formatFileSize(asset.size)}</span>
          <span>{formatRelativeTime(asset.updatedAt)}</span>
        </div>
      </div>
    </div>
  );
}

/* ======== 资产行 ======== */

function AssetRow({
  asset,
  onPreview,
  onDelete,
}: {
  asset: GameAsset;
  onPreview: () => void;
  onDelete: () => void;
}) {
  const typeInfo = typeConfig[asset.type] ?? typeConfig.image!;

  return (
    <div className="flex items-center gap-4 px-4 py-3 hover:bg-accent/50 transition-colors">
      <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-muted/30 flex-shrink-0">
        <typeInfo.icon className={cn("h-5 w-5", typeInfo.color)} />
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium truncate">{asset.name}</p>
        <p className="text-xs text-muted-foreground">
          {typeInfo.label} · {formatFileSize(asset.size)} ·{" "}
          {formatDate(asset.createdAt)}
        </p>
      </div>
      <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
        <button
          onClick={onPreview}
          className="p-1.5 rounded-lg hover:bg-accent text-muted-foreground hover:text-foreground transition-colors"
          title="预览"
        >
          <Eye className="h-3.5 w-3.5" />
        </button>
        <button className="p-1.5 rounded-lg hover:bg-accent text-muted-foreground hover:text-foreground transition-colors" title="下载">
          <Download className="h-3.5 w-3.5" />
        </button>
        <button
          onClick={onDelete}
          className="p-1.5 rounded-lg hover:bg-destructive/10 text-muted-foreground hover:text-destructive transition-colors"
          title="删除"
        >
          <Trash2 className="h-3.5 w-3.5" />
        </button>
      </div>
    </div>
  );
}

/* ======== 资产预览弹窗 ======== */

function AssetPreview({
  asset,
  onClose,
}: {
  asset: GameAsset;
  onClose: () => void;
}) {
  const typeInfo = typeConfig[asset.type] ?? typeConfig.image!;

  return (
    <>
      <div className="fixed inset-0 z-50 bg-background/80 backdrop-blur-sm" onClick={onClose} />
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
        <div className="w-full max-w-2xl rounded-2xl border border-border bg-card shadow-2xl overflow-hidden">
          <div className="flex items-center justify-between px-4 py-3 border-b border-border">
            <div className="flex items-center gap-2">
              <typeInfo.icon className={cn("h-4 w-4", typeInfo.color)} />
              <h3 className="text-sm font-semibold">{asset.name}</h3>
            </div>
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg hover:bg-accent text-muted-foreground hover:text-foreground transition-colors"
            >
              ×
            </button>
          </div>

          {/* 预览内容 */}
          <div className="aspect-video bg-muted/30 flex items-center justify-center">
            {asset.type === "audio" ? (
              <div className="text-center">
                <Music className="h-16 w-16 text-emerald-400 mx-auto mb-4" />
                <p className="text-sm text-muted-foreground">音频文件</p>
                <audio controls className="mt-4">
                  <source src={asset.url} />
                </audio>
              </div>
            ) : asset.thumbnailUrl ? (
              <img
                src={asset.thumbnailUrl}
                alt={asset.name}
                className="max-h-full max-w-full object-contain"
              />
            ) : (
              <div className="text-center">
                <typeInfo.icon
                  className={cn("h-16 w-16 mx-auto mb-4", typeInfo.color, "opacity-30")}
                />
                <p className="text-sm text-muted-foreground">暂无可预览内容</p>
              </div>
            )}
          </div>

          {/* 信息 */}
          <div className="p-4 grid grid-cols-2 gap-4 text-xs">
            <div>
              <span className="text-muted-foreground">类型</span>
              <p className="mt-0.5 font-medium">{typeInfo.label}</p>
            </div>
            <div>
              <span className="text-muted-foreground">大小</span>
              <p className="mt-0.5 font-medium">{formatFileSize(asset.size)}</p>
            </div>
            <div>
              <span className="text-muted-foreground">创建时间</span>
              <p className="mt-0.5 font-medium">{formatDate(asset.createdAt)}</p>
            </div>
            <div>
              <span className="text-muted-foreground">更新时间</span>
              <p className="mt-0.5 font-medium">{formatDate(asset.updatedAt)}</p>
            </div>
          </div>

          {/* 操作 */}
          <div className="flex items-center gap-2 p-4 pt-0">
            <button className="inline-flex items-center gap-1.5 rounded-lg bg-primary px-4 py-2 text-xs font-medium text-primary-foreground hover:bg-primary/90 transition-colors">
              <Download className="h-3.5 w-3.5" />
              下载
            </button>
            <button
              onClick={onClose}
              className="inline-flex items-center gap-1.5 rounded-lg border border-input px-4 py-2 text-xs font-medium hover:bg-accent transition-colors"
            >
              关闭
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
