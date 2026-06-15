"use client";

import { useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import { useQuery, useMutation } from "@tanstack/react-query";
import {
  Save,
  Undo2,
  Redo2,
  Package,
  Play,
  ArrowLeft,
  ChevronRight,
  ChevronDown,
  Plus,
  Trash2,
  Box,
  Camera,
  Lightbulb,
  MousePointer2,
  Type,
  Circle,
  Square,
  Triangle,
  Image,
  Move3D,
  Grid3X3,
  Clock,
  HardDrive,
  RefreshCw,
} from "lucide-react";
import Link from "next/link";
import { apiClient } from "@/lib/api-client";
import { cn } from "@/lib/utils";
import { LoadingSpinner } from "@/components/shared/loading-spinner";
import { ErrorBoundary } from "@/components/shared/error-boundary";
import { toast } from "sonner";
import type { SceneNode, GameProject } from "@/types/api";

interface EditorState {
  selectedNodeId: string | null;
  history: unknown[];
  historyIndex: number;
}

export default function GameEditorPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.projectId as string;

  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [lastSaved, setLastSaved] = useState<Date | null>(null);

  const {
    data: project,
    isLoading: projectLoading,
    isError: projectError,
    refetch: refetchProject,
  } = useQuery({
    queryKey: ["project", projectId],
    queryFn: () => apiClient.get<GameProject>(`/projects/${projectId}`),
  });

  const {
    data: scenes,
    isLoading: scenesLoading,
    refetch: refetchScenes,
  } = useQuery({
    queryKey: ["project-scenes", projectId],
    queryFn: () =>
      apiClient.get<SceneNode[]>(`/projects/${projectId}/scenes`),
  });

  const saveMutation = useMutation({
    mutationFn: (data: unknown) =>
      apiClient.put(`/projects/${projectId}`, data),
    onSuccess: () => {
      setLastSaved(new Date());
      toast.success("项目已保存");
    },
    onError: () => {
      toast.error("保存失败");
    },
  });

  const selectedNode = scenes?.find((s) => s.id === selectedNodeId);

  const handleSave = () => {
    saveMutation.mutate({ scenes });
  };

  const handleBuild = () => {
    toast.info("构建已启动，请在构建记录中查看进度");
  };

  const handlePreview = () => {
    router.push(`/projects/${projectId}/preview`);
  };

  const isLoading = projectLoading || scenesLoading;
  const isError = projectError;

  return (
    <ErrorBoundary onRetry={() => { refetchProject(); refetchScenes(); }}>
      <div className="flex flex-col h-[calc(100vh-7rem)] -m-6 lg:-m-8">
        {/* 顶部工具栏 */}
        <div className="flex items-center justify-between h-12 px-4 border-b border-border bg-card flex-shrink-0">
          <div className="flex items-center gap-3">
            <Link
              href={`/projects/${projectId}`}
              className="text-muted-foreground hover:text-foreground transition-colors"
            >
              <ArrowLeft className="h-4 w-4" />
            </Link>
            <div className="h-4 w-px bg-border" />
            <h2 className="text-sm font-semibold truncate max-w-[200px]">
              {project?.title || "游戏编辑器"}
            </h2>
            <span className="text-xs text-muted-foreground">
              编辑器
            </span>
          </div>

          <div className="flex items-center gap-1">
            <button
              onClick={handleSave}
              disabled={saveMutation.isPending}
              className="inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium hover:bg-accent transition-colors disabled:opacity-50"
              title="保存 (Ctrl+S)"
            >
              <Save className="h-3.5 w-3.5" />
              保存
            </button>
            <div className="h-4 w-px bg-border mx-1" />
            <button
              className="inline-flex items-center justify-center rounded-lg p-1.5 text-muted-foreground hover:bg-accent hover:text-accent-foreground transition-colors"
              title="撤销"
            >
              <Undo2 className="h-3.5 w-3.5" />
            </button>
            <button
              className="inline-flex items-center justify-center rounded-lg p-1.5 text-muted-foreground hover:bg-accent hover:text-accent-foreground transition-colors"
              title="重做"
            >
              <Redo2 className="h-3.5 w-3.5" />
            </button>
            <div className="h-4 w-px bg-border mx-1" />
            <button
              onClick={handleBuild}
              className="inline-flex items-center gap-1.5 rounded-lg bg-secondary px-3 py-1.5 text-xs font-medium hover:bg-secondary/80 transition-colors"
            >
              <Package className="h-3.5 w-3.5" />
              构建
            </button>
            <button
              onClick={handlePreview}
              className="inline-flex items-center gap-1.5 rounded-lg bg-primary px-3 py-1.5 text-xs font-medium text-primary-foreground hover:bg-primary/90 transition-colors"
            >
              <Play className="h-3.5 w-3.5" />
              预览
            </button>
          </div>
        </div>

        {isLoading ? (
          <div className="flex-1 flex items-center justify-center">
            <LoadingSpinner size="lg" text="加载编辑器中..." />
          </div>
        ) : isError ? (
          <div className="flex-1 flex flex-col items-center justify-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-destructive/10">
              <Box className="h-6 w-6 text-destructive" />
            </div>
            <p className="text-sm text-muted-foreground">加载编辑器失败</p>
            <button
              onClick={() => { refetchProject(); refetchScenes(); }}
              className="inline-flex items-center gap-2 rounded-lg bg-secondary px-4 py-2 text-sm font-medium text-secondary-foreground hover:bg-secondary/80 transition-colors"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              重试
            </button>
          </div>
        ) : (
          <div className="flex flex-1 overflow-hidden">
            {/* 左侧场景层级树 */}
            <SceneTree
              scenes={scenes || []}
              selectedNodeId={selectedNodeId}
              onSelect={setSelectedNodeId}
            />

            {/* 中间编辑画布 */}
            <EditorCanvas selectedNodeId={selectedNodeId} />

            {/* 右侧属性面板 */}
            <PropertyPanel
              node={selectedNode || null}
              onChange={(props) => {
                console.log("Properties changed:", props);
              }}
            />
          </div>
        )}

        {/* 底部状态栏 */}
        <div className="flex items-center justify-between h-8 px-4 border-t border-border bg-card flex-shrink-0 text-[11px] text-muted-foreground">
          <div className="flex items-center gap-4">
            <span className="inline-flex items-center gap-1">
              <HardDrive className="h-3 w-3" />
              {project?.status === "draft" ? "草稿" : project?.status || "未知"}
            </span>
            <span>
              {scenes?.length || 0} 个场景
            </span>
          </div>
          <div className="flex items-center gap-4">
            {lastSaved && (
              <span className="inline-flex items-center gap-1">
                <Clock className="h-3 w-3" />
                最后保存: {lastSaved.toLocaleTimeString("zh-CN")}
              </span>
            )}
            <span>AI创作工作台 v0.1</span>
          </div>
        </div>
      </div>
    </ErrorBoundary>
  );
}

/* ======== 场景层级树 ======== */

interface SceneTreeProps {
  scenes: SceneNode[];
  selectedNodeId: string | null;
  onSelect: (id: string) => void;
}

function SceneTree({ scenes, selectedNodeId, onSelect }: SceneTreeProps) {
  return (
    <div className="w-60 border-r border-border bg-card flex-shrink-0 overflow-hidden flex flex-col">
      <div className="flex items-center justify-between px-3 py-2 border-b border-border">
        <span className="text-xs font-semibold">场景层级</span>
        <button className="p-1 rounded hover:bg-accent text-muted-foreground hover:text-foreground transition-colors">
          <Plus className="h-3.5 w-3.5" />
        </button>
      </div>
      <div className="flex-1 overflow-y-auto p-1">
        {scenes.length === 0 ? (
          <div className="flex flex-col items-center justify-center gap-2 py-10 px-4 text-center">
            <Box className="h-6 w-6 text-muted-foreground/30" />
            <p className="text-xs text-muted-foreground">暂无场景节点</p>
            <button className="text-xs text-primary hover:underline">
              创建根节点
            </button>
          </div>
        ) : (
          scenes.map((scene) => (
            <SceneTreeNode
              key={scene.id}
              node={scene}
              selectedNodeId={selectedNodeId}
              onSelect={onSelect}
              depth={0}
            />
          ))
        )}
      </div>
    </div>
  );
}

function SceneTreeNode({
  node,
  selectedNodeId,
  onSelect,
  depth,
}: {
  node: SceneNode;
  selectedNodeId: string | null;
  onSelect: (id: string) => void;
  depth: number;
}) {
  const [expanded, setExpanded] = useState(node.isExpanded ?? true);
  const hasChildren = node.children && node.children.length > 0;

  const getIcon = (type: string) => {
    switch (type.toLowerCase()) {
      case "camera":
        return Camera;
      case "light":
        return Lightbulb;
      case "mesh":
        return Box;
      case "sprite":
        return Image;
      case "collision":
        return Grid3X3;
      default:
        return Box;
    }
  };

  const Icon = getIcon(node.type);

  return (
    <div>
      <button
        onClick={() => onSelect(node.id)}
        onDoubleClick={() => hasChildren && setExpanded(!expanded)}
        className={cn(
          "flex items-center gap-1.5 w-full rounded-md px-2 py-1 text-left text-xs transition-colors",
          selectedNodeId === node.id
            ? "bg-primary/10 text-primary"
            : "hover:bg-accent/50 text-foreground"
        )}
        style={{ paddingLeft: `${depth * 16 + 8}px` }}
      >
        {hasChildren ? (
          <button
            onClick={(e) => {
              e.stopPropagation();
              setExpanded(!expanded);
            }}
            className="p-0.5 rounded hover:bg-accent flex-shrink-0"
          >
            {expanded ? (
              <ChevronDown className="h-3 w-3" />
            ) : (
              <ChevronRight className="h-3 w-3" />
            )}
          </button>
        ) : (
          <span className="w-4" />
        )}
        <Icon className="h-3.5 w-3.5 flex-shrink-0 text-muted-foreground" />
        <span className="truncate">{node.name}</span>
      </button>
      {expanded &&
        hasChildren &&
        node.children.map((child) => (
          <SceneTreeNode
            key={child.id}
            node={child}
            selectedNodeId={selectedNodeId}
            onSelect={onSelect}
            depth={depth + 1}
          />
        ))}
    </div>
  );
}

/* ======== 编辑画布 ======== */

function EditorCanvas({ selectedNodeId }: { selectedNodeId: string | null }) {
  return (
    <div className="flex-1 bg-muted/30 relative overflow-hidden flex items-center justify-center">
      {/* 网格背景 */}
      <div
        className="absolute inset-0 opacity-[0.03]"
        style={{
          backgroundImage: `
            linear-gradient(rgba(255,255,255,0.1) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,0.1) 1px, transparent 1px)
          `,
          backgroundSize: "40px 40px",
        }}
      />

      {/* 画布占位内容 */}
      <div className="relative z-10 text-center">
        <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-card/50 backdrop-blur-sm border border-border/50 mb-4 mx-auto">
          <Grid3X3 className="h-10 w-10 text-muted-foreground/30" />
        </div>
        <h3 className="text-sm font-semibold text-muted-foreground">
          游戏编辑画布
        </h3>
        <p className="mt-1 text-xs text-muted-foreground/60 max-w-xs">
          {selectedNodeId
            ? "选中节点将在此处显示"
            : "从左侧场景树中选择节点开始编辑"}
        </p>

        {/* 工具栏提示 */}
        <div className="mt-6 flex items-center justify-center gap-2">
          {[
            { icon: MousePointer2, label: "选择" },
            { icon: Move3D, label: "移动" },
            { icon: Square, label: "旋转" },
            { icon: Box, label: "缩放" },
          ].map((tool) => (
            <button
              key={tool.label}
              className="flex items-center gap-1.5 rounded-lg border border-border/50 bg-card/50 px-3 py-1.5 text-xs text-muted-foreground hover:bg-card hover:text-foreground hover:border-border transition-colors backdrop-blur-sm"
              title={tool.label}
            >
              <tool.icon className="h-3.5 w-3.5" />
              {tool.label}
            </button>
          ))}
        </div>
      </div>

      {/* 视口指示器 */}
      <div className="absolute bottom-4 left-4 flex items-center gap-3 text-[10px] text-muted-foreground/50">
        <span>视口: 1920 × 1080</span>
        <span>缩放: 100%</span>
        <span>FPS: 60</span>
      </div>
    </div>
  );
}

/* ======== 属性面板 ======== */

interface PropertyPanelProps {
  node: SceneNode | null;
  onChange: (props: Record<string, unknown>) => void;
}

function PropertyPanel({ node, onChange }: PropertyPanelProps) {
  if (!node) {
    return (
      <div className="w-64 border-l border-border bg-card flex-shrink-0 overflow-hidden flex flex-col">
        <div className="px-3 py-2 border-b border-border">
          <span className="text-xs font-semibold">属性面板</span>
        </div>
        <div className="flex-1 flex items-center justify-center p-4">
          <p className="text-xs text-muted-foreground text-center">
            选择场景节点以查看属性
          </p>
        </div>
      </div>
    );
  }

  const properties = node.properties || {};
  const editableProps = ["name", "position_x", "position_y", "position_z", "scale_x", "scale_y", "scale_z", "rotation", "visible"];

  return (
    <div className="w-64 border-l border-border bg-card flex-shrink-0 overflow-hidden flex flex-col">
      <div className="px-3 py-2 border-b border-border">
        <span className="text-xs font-semibold">属性</span>
        <p className="text-[10px] text-muted-foreground mt-0.5 truncate">
          {node.name}
        </p>
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-3">
        {/* 节点类型 */}
        <div>
          <label className="text-[10px] font-medium text-muted-foreground uppercase tracking-wider">
            类型
          </label>
          <p className="text-xs mt-0.5">{node.type}</p>
        </div>

        {/* 可编辑属性 */}
        {editableProps.map((prop) => {
          const value = prop === "name" ? node.name : (properties[prop] ?? "");
          const isBoolean = typeof value === "boolean";

          if (isBoolean) {
            return (
              <div key={prop}>
                <label className="text-[10px] font-medium text-muted-foreground uppercase tracking-wider">
                  {prop}
                </label>
                <div className="mt-1">
                  <button
                    onClick={() =>
                      onChange({ ...properties, [prop]: !value })
                    }
                    className={cn(
                      "relative inline-flex h-5 w-9 items-center rounded-full transition-colors",
                      value ? "bg-primary" : "bg-muted"
                    )}
                  >
                    <span
                      className={cn(
                        "inline-block h-4 w-4 rounded-full bg-white shadow transition-transform",
                        value ? "translate-x-[18px]" : "translate-x-0.5"
                      )}
                    />
                  </button>
                </div>
              </div>
            );
          }

          return (
            <div key={prop}>
              <label
                htmlFor={`prop-${prop}`}
                className="text-[10px] font-medium text-muted-foreground uppercase tracking-wider"
              >
                {prop.replace(/_/g, " ")}
              </label>
              <input
                id={`prop-${prop}`}
                type={typeof value === "number" ? "number" : "text"}
                value={typeof value === "number" ? value : String(value)}
                onChange={(e) => {
                  const newValue =
                    typeof value === "number"
                      ? parseFloat(e.target.value) || 0
                      : e.target.value;
                  onChange({ ...properties, [prop]: newValue });
                }}
                className="mt-1 flex h-7 w-full rounded-md border border-input bg-background px-2 text-xs ring-offset-background focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
              />
            </div>
          );
        })}

        {/* 删除按钮 */}
        <button className="inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium text-destructive hover:bg-destructive/10 transition-colors w-full justify-center mt-4">
          <Trash2 className="h-3.5 w-3.5" />
          删除节点
        </button>
      </div>
    </div>
  );
}
