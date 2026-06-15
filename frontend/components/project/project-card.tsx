"use client";

import Link from "next/link";
import {
  Clock,
  Gamepad2,
  MoreHorizontal,
  Pencil,
  Play,
  Trash2,
} from "lucide-react";
import { cn, formatRelativeTime } from "@/lib/utils";

export interface GameProject {
  id: string;
  title: string;
  description?: string;
  thumbnail?: string;
  gameType: "2d" | "2.5d" | "3d";
  genre: string;
  status: "draft" | "in_progress" | "completed" | "archived";
  updatedAt: string;
  sceneCount?: number;
}

const statusConfig = {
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
    className: "bg-muted text-muted-foreground line-through",
  },
};

const gameTypeConfig = {
  "2d": "2D",
  "2.5d": "2.5D",
  "3d": "3D",
};

interface ProjectCardProps {
  project: GameProject;
  onDelete?: (id: string) => void;
}

export function ProjectCard({ project, onDelete }: ProjectCardProps) {
  const status = statusConfig[project.status];

  return (
    <Link
      href={`/projects/${project.id}`}
      className="group relative flex flex-col rounded-xl border border-border bg-card transition-all hover:border-primary/30 hover:shadow-lg hover:shadow-primary/5"
    >
      {/* 缩略图 */}
      <div className="relative aspect-video overflow-hidden rounded-t-xl bg-gradient-to-br from-secondary/50 to-muted">
        {project.thumbnail ? (
          <img
            src={project.thumbnail}
            alt={project.title}
            className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center">
            <Gamepad2 className="h-12 w-12 text-muted-foreground/30" />
          </div>
        )}

        {/* 悬浮操作按钮 */}
        <div className="absolute inset-0 flex items-center justify-center gap-2 bg-background/60 opacity-0 backdrop-blur-sm transition-opacity group-hover:opacity-100">
          <button
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
            }}
            className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-primary-foreground shadow hover:bg-primary/90 transition-colors"
            title="编辑"
          >
            <Pencil className="h-4 w-4" />
          </button>
          <Link
            href={`/projects/${project.id}/preview`}
            onClick={(e) => e.stopPropagation()}
            className="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-500 text-white shadow hover:bg-emerald-600 transition-colors"
            title="预览"
          >
            <Play className="h-4 w-4" />
          </Link>
          <button
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              onDelete?.(project.id);
            }}
            className="flex h-9 w-9 items-center justify-center rounded-lg bg-destructive text-destructive-foreground shadow hover:bg-destructive/90 transition-colors"
            title="删除"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>

        {/* 状态标签 */}
        <div className="absolute left-3 top-3">
          <span
            className={cn(
              "inline-flex items-center rounded-md px-2 py-0.5 text-xs font-medium",
              status.className
            )}
          >
            {status.label}
          </span>
        </div>

        {/* 游戏类型标签 */}
        <div className="absolute right-3 top-3">
          <span className="inline-flex items-center rounded-md bg-background/80 backdrop-blur-sm px-2 py-0.5 text-xs font-medium text-foreground border border-border/50">
            {gameTypeConfig[project.gameType]}
          </span>
        </div>
      </div>

      {/* 信息区域 */}
      <div className="flex flex-1 flex-col gap-2 p-4">
        <h3 className="font-semibold text-sm truncate">{project.title}</h3>
        {project.description && (
          <p className="text-xs text-muted-foreground line-clamp-2">
            {project.description}
          </p>
        )}
        <div className="mt-auto flex items-center justify-between pt-2">
          <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
            <Clock className="h-3 w-3" />
            {formatRelativeTime(project.updatedAt)}
          </span>
          <span className="text-xs text-muted-foreground">
            {project.genre}
          </span>
        </div>
      </div>
    </Link>
  );
}
