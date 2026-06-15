"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation } from "@tanstack/react-query";
import {
  ArrowLeft,
  Sparkles,
  Gamepad2,
  Wand2,
  Loader2,
  ChevronLeft,
} from "lucide-react";
import Link from "next/link";
import { apiClient } from "@/lib/api-client";
import { cn } from "@/lib/utils";
import { toast } from "sonner";
import type { GameType, GameGenre } from "@/types/api";

const gameTypes: { value: GameType; label: string; description: string }[] = [
  {
    value: "2d",
    label: "2D",
    description: "经典2D平面游戏，适合平台跳跃、横版动作等",
  },
  {
    value: "2.5d",
    label: "2.5D",
    description: "2D玩法+3D视觉，兼具经典与立体感",
  },
  {
    value: "3d",
    label: "3D",
    description: "全3D游戏，自由视角和空间探索",
  },
];

const genres: { value: GameGenre; label: string }[] = [
  { value: "platformer", label: "平台跳跃" },
  { value: "rpg", label: "角色扮演 (RPG)" },
  { value: "puzzle", label: "解谜" },
  { value: "action", label: "动作" },
  { value: "shooter", label: "射击" },
  { value: "strategy", label: "策略" },
  { value: "simulation", label: "模拟" },
  { value: "adventure", label: "冒险" },
  { value: "sports", label: "体育" },
  { value: "racing", label: "竞速" },
];

export default function CreateProjectPage() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [gameType, setGameType] = useState<GameType>("2d");
  const [genre, setGenre] = useState<GameGenre>("platformer");
  const [aiPrompt, setAiPrompt] = useState("");
  const [useAI, setUseAI] = useState(false);

  const createMutation = useMutation({
    mutationFn: (data: {
      title: string;
      description?: string;
      gameType: GameType;
      genre: GameGenre;
      aiPrompt?: string;
    }) => apiClient.post<{ id: string }>("/projects", data),
    onSuccess: (data) => {
      toast.success("项目创建成功");
      router.push(`/projects/${data.id}`);
    },
    onError: () => {
      toast.error("创建项目失败，请重试");
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) {
      toast.error("请输入项目标题");
      return;
    }
    createMutation.mutate({
      title: title.trim(),
      description: description.trim() || undefined,
      gameType,
      genre,
      aiPrompt: useAI ? aiPrompt.trim() || undefined : undefined,
    });
  };

  return (
    <div className="mx-auto max-w-2xl space-y-8">
      {/* 返回按钮 */}
      <Link
        href="/projects"
        className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground transition-colors"
      >
        <ChevronLeft className="h-4 w-4" />
        返回项目列表
      </Link>

      {/* 页面标题 */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight">创建新项目</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          设置项目基本信息，开启你的游戏创作之旅
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* 项目标题 */}
        <div className="space-y-2">
          <label
            htmlFor="title"
            className="text-sm font-medium text-foreground"
          >
            项目标题 <span className="text-destructive">*</span>
          </label>
          <input
            id="title"
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="输入项目名称..."
            maxLength={100}
            className="flex h-10 w-full rounded-xl border border-input bg-background px-4 text-sm ring-offset-background placeholder:text-muted-foreground/60 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
          />
        </div>

        {/* 项目描述 */}
        <div className="space-y-2">
          <label
            htmlFor="description"
            className="text-sm font-medium text-foreground"
          >
            项目描述
          </label>
          <textarea
            id="description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="简要描述你的游戏项目..."
            rows={3}
            maxLength={500}
            className="flex w-full rounded-xl border border-input bg-background px-4 py-2.5 text-sm ring-offset-background placeholder:text-muted-foreground/60 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 resize-none"
          />
        </div>

        {/* 游戏类型选择 */}
        <div className="space-y-3">
          <label className="text-sm font-medium text-foreground">
            游戏类型
          </label>
          <div className="grid grid-cols-3 gap-3">
            {gameTypes.map((type) => (
              <button
                key={type.value}
                type="button"
                onClick={() => setGameType(type.value)}
                className={cn(
                  "flex flex-col items-center gap-2 rounded-xl border p-4 text-center transition-all",
                  gameType === type.value
                    ? "border-primary/50 bg-primary/5 ring-1 ring-primary/20"
                    : "border-border bg-card hover:border-primary/20 hover:bg-accent/50"
                )}
              >
                <Gamepad2
                  className={cn(
                    "h-6 w-6",
                    gameType === type.value
                      ? "text-primary"
                      : "text-muted-foreground"
                  )}
                />
                <span
                  className={cn(
                    "text-sm font-medium",
                    gameType === type.value
                      ? "text-foreground"
                      : "text-muted-foreground"
                  )}
                >
                  {type.label}
                </span>
                <span className="text-[10px] text-muted-foreground leading-tight">
                  {type.description}
                </span>
              </button>
            ))}
          </div>
        </div>

        {/* 游戏类别 */}
        <div className="space-y-2">
          <label
            htmlFor="genre"
            className="text-sm font-medium text-foreground"
          >
            游戏类别
          </label>
          <select
            id="genre"
            value={genre}
            onChange={(e) => setGenre(e.target.value as GameGenre)}
            className="flex h-10 w-full rounded-xl border border-input bg-background px-4 text-sm ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
          >
            {genres.map((g) => (
              <option key={g.value} value={g.value}>
                {g.label}
              </option>
            ))}
          </select>
        </div>

        {/* AI辅助描述 */}
        <div className="space-y-3 rounded-xl border border-border bg-card p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-primary" />
              <span className="text-sm font-medium">AI辅助描述</span>
            </div>
            <button
              type="button"
              onClick={() => setUseAI(!useAI)}
              className={cn(
                "relative inline-flex h-6 w-11 items-center rounded-full transition-colors",
                useAI ? "bg-primary" : "bg-muted"
              )}
            >
              <span
                className={cn(
                  "inline-block h-5 w-5 rounded-full bg-white shadow transition-transform",
                  useAI ? "translate-x-[22px]" : "translate-x-0.5"
                )}
              />
            </button>
          </div>
          {useAI && (
            <div className="space-y-2 animate-in fade-in slide-in-from-top-2">
              <textarea
                value={aiPrompt}
                onChange={(e) => setAiPrompt(e.target.value)}
                placeholder="用自然语言描述你想要的游戏玩法、风格、机制等，AI将自动生成游戏设计..."
                rows={3}
                className="flex w-full rounded-lg border border-input bg-background px-4 py-2.5 text-sm ring-offset-background placeholder:text-muted-foreground/60 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 resize-none"
              />
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  className="inline-flex items-center gap-1.5 rounded-lg border border-input px-3 py-1.5 text-xs hover:bg-accent transition-colors"
                >
                  <Wand2 className="h-3 w-3" />
                  生成描述
                </button>
                <span className="text-[10px] text-muted-foreground">
                  使用AI根据你的输入生成详细的游戏设计文档
                </span>
              </div>
            </div>
          )}
        </div>

        {/* 提交按钮 */}
        <div className="flex items-center gap-3 pt-2">
          <button
            type="submit"
            disabled={createMutation.isPending || !title.trim()}
            className="inline-flex items-center gap-2 rounded-lg bg-primary px-6 py-2.5 text-sm font-medium text-primary-foreground shadow hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {createMutation.isPending ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                创建中...
              </>
            ) : (
              <>
                <Gamepad2 className="h-4 w-4" />
                创建项目
              </>
            )}
          </button>
          <Link
            href="/projects"
            className="inline-flex items-center gap-2 rounded-lg border border-input px-6 py-2.5 text-sm font-medium hover:bg-accent transition-colors"
          >
            取消
          </Link>
        </div>
      </form>
    </div>
  );
}
