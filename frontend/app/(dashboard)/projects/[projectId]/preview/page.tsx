"use client";

import { useState, useCallback, useEffect, useRef } from "react";
import { useParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import {
  Play,
  Pause,
  Maximize,
  Minimize,
  RefreshCw,
  Bug,
  Settings2,
  PanelRightClose,
  PanelRight,
  SlidersHorizontal,
  ArrowLeft,
  Gamepad2,
} from "lucide-react";
import Link from "next/link";
import { apiClient } from "@/lib/api-client";
import { cn } from "@/lib/utils";
import { LoadingSpinner } from "@/components/shared/loading-spinner";
import { ErrorBoundary } from "@/components/shared/error-boundary";
import type { GameProject, GameParams } from "@/types/api";

const defaultParams: GameParams = {
  speed: 1.0,
  gravity: 9.8,
  lives: 3,
  difficulty: 1,
  volume: 0.8,
  playerScale: 1.0,
  jumpForce: 10.0,
  moveSpeed: 5.0,
};

export default function GamePreviewPage() {
  const params = useParams();
  const projectId = params.projectId as string;

  const [isPlaying, setIsPlaying] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [showDebug, setShowDebug] = useState(false);
  const [showParams, setShowParams] = useState(true);
  const [gameParams, setGameParams] = useState<GameParams>(defaultParams);
  const wsRef = useRef<WebSocket | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  const { data: project, isLoading, isError, refetch } = useQuery({
    queryKey: ["project", projectId],
    queryFn: () => apiClient.get<GameProject>(`/projects/${projectId}`),
  });

  // WebSocket 连接用于实时参数同步
  useEffect(() => {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/ws/preview/${projectId}`;

    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log("Preview WebSocket connected");
      };

      ws.onclose = () => {
        console.log("Preview WebSocket disconnected");
      };
    } catch {
      console.warn("WebSocket connection failed, using local params only");
    }

    return () => {
      ws?.close();
    };
  }, [projectId]);

  const sendParams = useCallback(
    (params: GameParams) => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(
          JSON.stringify({ type: "params_update", params })
        );
      }
    },
    []
  );

  const handleParamChange = (key: string, value: number) => {
    const newParams = { ...gameParams, [key]: value };
    setGameParams(newParams);
    sendParams(newParams);
  };

  const toggleFullscreen = () => {
    if (!containerRef.current) return;
    if (!isFullscreen) {
      containerRef.current.requestFullscreen?.();
    } else {
      document.exitFullscreen?.();
    }
    setIsFullscreen(!isFullscreen);
  };

  const handleRefresh = () => {
    setIsPlaying(false);
    setTimeout(() => setIsPlaying(true), 100);
  };

  return (
    <ErrorBoundary onRetry={() => refetch()}>
      <div className="flex flex-col h-[calc(100vh-7rem)] -m-6 lg:-m-8">
        {isLoading ? (
          <div className="flex-1 flex items-center justify-center">
            <LoadingSpinner size="lg" text="加载预览中..." />
          </div>
        ) : isError ? (
          <div className="flex-1 flex flex-col items-center justify-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-destructive/10">
              <Gamepad2 className="h-6 w-6 text-destructive" />
            </div>
            <p className="text-sm text-muted-foreground">加载预览失败</p>
            <button
              onClick={() => refetch()}
              className="inline-flex items-center gap-2 rounded-lg bg-secondary px-4 py-2 text-sm font-medium text-secondary-foreground hover:bg-secondary/80 transition-colors"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              重试
            </button>
          </div>
        ) : (
          <div className="flex flex-1 overflow-hidden" ref={containerRef}>
            {/* 游戏预览区域 */}
            <div className="flex-1 flex flex-col bg-black">
              {/* 预览控制栏 */}
              <div className="flex items-center justify-between h-10 px-4 bg-card/80 backdrop-blur-xl border-b border-border flex-shrink-0">
                <div className="flex items-center gap-3">
                  <Link
                    href={`/projects/${projectId}`}
                    className="text-muted-foreground hover:text-foreground transition-colors"
                  >
                    <ArrowLeft className="h-4 w-4" />
                  </Link>
                  <div className="h-4 w-px bg-border" />
                  <span className="text-xs font-medium truncate max-w-[200px]">
                    {project?.title || "游戏预览"}
                  </span>
                </div>

                <div className="flex items-center gap-1">
                  <button
                    onClick={() => setIsPlaying(!isPlaying)}
                    className={cn(
                      "inline-flex items-center justify-center rounded-lg p-1.5 transition-colors",
                      isPlaying
                        ? "text-emerald-400 hover:bg-emerald-400/10"
                        : "text-muted-foreground hover:bg-accent"
                    )}
                    title={isPlaying ? "暂停" : "播放"}
                  >
                    {isPlaying ? (
                      <Pause className="h-4 w-4" />
                    ) : (
                      <Play className="h-4 w-4" />
                    )}
                  </button>
                  <button
                    onClick={handleRefresh}
                    className="inline-flex items-center justify-center rounded-lg p-1.5 text-muted-foreground hover:bg-accent transition-colors"
                    title="刷新"
                  >
                    <RefreshCw className="h-4 w-4" />
                  </button>
                  <button
                    onClick={toggleFullscreen}
                    className="inline-flex items-center justify-center rounded-lg p-1.5 text-muted-foreground hover:bg-accent transition-colors"
                    title={isFullscreen ? "退出全屏" : "全屏"}
                  >
                    {isFullscreen ? (
                      <Minimize className="h-4 w-4" />
                    ) : (
                      <Maximize className="h-4 w-4" />
                    )}
                  </button>
                  <div className="h-4 w-px bg-border mx-1" />
                  <button
                    onClick={() => setShowDebug(!showDebug)}
                    className={cn(
                      "inline-flex items-center gap-1.5 rounded-lg px-2 py-1 text-xs transition-colors",
                      showDebug
                        ? "bg-amber-400/10 text-amber-400"
                        : "text-muted-foreground hover:bg-accent"
                    )}
                  >
                    <Bug className="h-3.5 w-3.5" />
                    调试
                  </button>
                  <button
                    onClick={() => setShowParams(!showParams)}
                    className={cn(
                      "inline-flex items-center justify-center rounded-lg p-1.5 transition-colors",
                      showParams
                        ? "text-primary"
                        : "text-muted-foreground hover:bg-accent"
                    )}
                    title="参数面板"
                  >
                    {showParams ? (
                      <PanelRightClose className="h-4 w-4" />
                    ) : (
                      <PanelRight className="h-4 w-4" />
                    )}
                  </button>
                </div>
              </div>

              {/* 游戏渲染区域 */}
              <div className="flex-1 relative overflow-hidden">
                {/* Canvas/iframe 占位 */}
                <div className="absolute inset-0 flex items-center justify-center bg-gradient-to-br from-muted/20 via-background to-muted/10">
                  <div className="text-center">
                    <div className="flex h-24 w-24 items-center justify-center rounded-2xl bg-card/50 backdrop-blur-sm border border-border/50 mb-6 mx-auto">
                      <Gamepad2 className="h-12 w-12 text-muted-foreground/30" />
                    </div>
                    {!isPlaying ? (
                      <>
                        <h3 className="text-sm font-semibold text-muted-foreground">
                          点击播放开始预览
                        </h3>
                        <button
                          onClick={() => setIsPlaying(true)}
                          className="mt-4 inline-flex items-center gap-2 rounded-xl bg-primary px-6 py-3 text-sm font-medium text-primary-foreground shadow-lg hover:bg-primary/90 transition-colors"
                        >
                          <Play className="h-4 w-4" />
                          启动预览
                        </button>
                      </>
                    ) : (
                      <div className="space-y-3">
                        <p className="text-sm text-muted-foreground">
                          游戏运行中...
                        </p>
                        <div className="flex items-center justify-center gap-1">
                          <span className="h-2 w-2 animate-bounce rounded-full bg-emerald-400" />
                          <span
                            className="h-2 w-2 animate-bounce rounded-full bg-emerald-400"
                            style={{ animationDelay: "0.15s" }}
                          />
                          <span
                            className="h-2 w-2 animate-bounce rounded-full bg-emerald-400"
                            style={{ animationDelay: "0.3s" }}
                          />
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* 调试面板 */}
                {showDebug && (
                  <div className="absolute left-4 top-4 w-72 rounded-xl border border-border bg-card/90 backdrop-blur-xl shadow-xl">
                    <div className="flex items-center justify-between px-3 py-2 border-b border-border">
                      <span className="text-xs font-semibold">调试面板</span>
                      <button
                        onClick={() => setShowDebug(false)}
                        className="text-muted-foreground hover:text-foreground"
                      >
                        ×
                      </button>
                    </div>
                    <div className="p-3 space-y-2 text-[11px] font-mono text-muted-foreground">
                      <div className="flex justify-between">
                        <span>FPS:</span>
                        <span className="text-emerald-400">60</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Draw Calls:</span>
                        <span>24</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Triangles:</span>
                        <span>12,480</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Memory:</span>
                        <span>128 MB</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Objects:</span>
                        <span>156</span>
                      </div>
                      <div className="border-t border-border pt-2 mt-2">
                        <div className="flex justify-between">
                          <span>Resolution:</span>
                          <span>1920×1080</span>
                        </div>
                        <div className="flex justify-between">
                          <span>VSync:</span>
                          <span className="text-emerald-400">ON</span>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* 右侧参数面板 */}
            {showParams && (
              <div className="w-64 border-l border-border bg-card flex-shrink-0 overflow-hidden flex flex-col">
                <div className="flex items-center justify-between px-3 py-2 border-b border-border">
                  <div className="flex items-center gap-2">
                    <SlidersHorizontal className="h-3.5 w-3.5 text-muted-foreground" />
                    <span className="text-xs font-semibold">游戏参数</span>
                  </div>
                </div>

                <div className="flex-1 overflow-y-auto p-3 space-y-4">
                  <ParamSlider
                    label="游戏速度"
                    value={gameParams.speed}
                    min={0.1}
                    max={5}
                    step={0.1}
                    unit="×"
                    onChange={(v) => handleParamChange("speed", v)}
                  />
                  <ParamSlider
                    label="重力"
                    value={gameParams.gravity}
                    min={0}
                    max={30}
                    step={0.1}
                    unit="m/s²"
                    onChange={(v) => handleParamChange("gravity", v)}
                  />
                  <ParamSlider
                    label="生命值"
                    value={gameParams.lives}
                    min={1}
                    max={99}
                    step={1}
                    onChange={(v) => handleParamChange("lives", v)}
                  />
                  <ParamSlider
                    label="难度"
                    value={gameParams.difficulty}
                    min={1}
                    max={10}
                    step={1}
                    onChange={(v) => handleParamChange("difficulty", v)}
                  />
                  <ParamSlider
                    label="音量"
                    value={gameParams.volume}
                    min={0}
                    max={1}
                    step={0.05}
                    unit="%"
                    displayValue={Math.round(gameParams.volume * 100)}
                    onChange={(v) => handleParamChange("volume", v)}
                  />
                  <ParamSlider
                    label="跳跃力度"
                    value={gameParams.jumpForce}
                    min={1}
                    max={50}
                    step={0.5}
                    onChange={(v) => handleParamChange("jumpForce", v)}
                  />
                  <ParamSlider
                    label="移动速度"
                    value={gameParams.moveSpeed}
                    min={1}
                    max={20}
                    step={0.5}
                    onChange={(v) => handleParamChange("moveSpeed", v)}
                  />
                  <ParamSlider
                    label="角色缩放"
                    value={gameParams.playerScale}
                    min={0.5}
                    max={3}
                    step={0.1}
                    unit="×"
                    onChange={(v) => handleParamChange("playerScale", v)}
                  />
                </div>

                {/* 重置按钮 */}
                <div className="p-3 border-t border-border">
                  <button
                    onClick={() => {
                      setGameParams(defaultParams);
                      sendParams(defaultParams);
                    }}
                    className="w-full rounded-lg border border-input px-3 py-2 text-xs font-medium hover:bg-accent transition-colors"
                  >
                    重置参数
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </ErrorBoundary>
  );
}

/* ======== 参数滑块 ======== */

interface ParamSliderProps {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  unit?: string;
  displayValue?: number;
  onChange: (value: number) => void;
}

function ParamSlider({
  label,
  value,
  min,
  max,
  step,
  unit,
  displayValue,
  onChange,
}: ParamSliderProps) {
  const display = displayValue ?? value;

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between">
        <label className="text-[11px] font-medium text-foreground">
          {label}
        </label>
        <span className="text-[11px] text-muted-foreground tabular-nums">
          {display}
          {unit && <span className="ml-0.5">{unit}</span>}
        </span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="w-full h-1.5 bg-muted rounded-full appearance-none cursor-pointer accent-primary [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:h-3.5 [&::-webkit-slider-thumb]:w-3.5 [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-primary [&::-webkit-slider-thumb]:shadow"
      />
    </div>
  );
}
