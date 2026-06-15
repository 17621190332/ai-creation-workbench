"use client";

import { useState, useCallback, useRef } from "react";
import { useSearchParams } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Plus,
  Search,
  MessageSquare,
  Trash2,
  Sparkles,
  FolderOpen,
  MoreHorizontal,
  PanelLeft,
} from "lucide-react";
import { apiClient } from "@/lib/api-client";
import { cn } from "@/lib/utils";
import { ChatInterface, type ChatMessage } from "@/components/ai/chat-interface";
import { LoadingSpinner } from "@/components/shared/loading-spinner";
import { ErrorBoundary } from "@/components/shared/error-boundary";
import { toast } from "sonner";
import type { ChatConversation, GameProject } from "@/types/api";

const modelOptions = [
  { label: "GPT-4o", value: "gpt-4o" },
  { label: "GPT-4o Mini", value: "gpt-4o-mini" },
  { label: "Claude 3.5 Sonnet", value: "claude-3.5-sonnet" },
  { label: "GLM-4", value: "glm-4" },
];

export default function AIChatPage() {
  const searchParams = useSearchParams();
  const initialProjectId = searchParams.get("projectId") || "";
  const queryClient = useQueryClient();

  const [activeConversationId, setActiveConversationId] = useState<
    string | null
  >(null);
  const [selectedModel, setSelectedModel] = useState("gpt-4o");
  const [selectedProjectId, setSelectedProjectId] =
    useState(initialProjectId);
  const [isStreaming, setIsStreaming] = useState(false);
  const [showSidebar, setShowSidebar] = useState(true);
  const abortRef = useRef<AbortController | null>(null);

  // 获取对话列表
  const {
    data: conversations,
    isLoading: conversationsLoading,
    refetch: refetchConversations,
  } = useQuery({
    queryKey: ["chat-conversations"],
    queryFn: () =>
      apiClient.get<ChatConversation[]>("/chat/conversations"),
  });

  // 获取项目列表（用于上下文选择）
  const { data: projects } = useQuery({
    queryKey: ["projects-for-chat"],
    queryFn: () =>
      apiClient.get<{ items: GameProject[] }>("/projects?pageSize=50"),
  });

  // 获取当前对话消息
  const {
    data: messages = [],
    isLoading: messagesLoading,
    refetch: refetchMessages,
  } = useQuery({
    queryKey: ["chat-messages", activeConversationId],
    queryFn: () =>
      apiClient.get<ChatMessage[]>(
        `/chat/conversations/${activeConversationId}/messages`
      ),
    enabled: !!activeConversationId,
  });

  // 创建新对话
  const createConversation = useMutation({
    mutationFn: (data: { title: string; model: string; projectId?: string }) =>
      apiClient.post<ChatConversation>("/chat/conversations", data),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["chat-conversations"] });
      setActiveConversationId(data.id);
      toast.success("新对话已创建");
    },
  });

  // 发送消息
  const handleSend = useCallback(
    async (content: string) => {
      if (!activeConversationId) {
        // 自动创建新对话
        createConversation.mutate({
          title: content.slice(0, 50),
          model: selectedModel,
          projectId: selectedProjectId || undefined,
        });
        return;
      }

      const controller = new AbortController();
      abortRef.current = controller;
      setIsStreaming(true);

      try {
        const response = await fetch(
          `/api/chat/conversations/${activeConversationId}/messages`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${localStorage.getItem("auth-token")}`,
            },
            body: JSON.stringify({
              content,
              model: selectedModel,
              projectId: selectedProjectId || undefined,
            }),
            signal: controller.signal,
          }
        );

        if (!response.ok) throw new Error("发送失败");

        // SSE 流式处理
        const reader = response.body?.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        if (reader) {
          while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            buffer += decoder.decode(value, { stream: true });
          }
        }

        await refetchMessages();
      } catch (err: unknown) {
        if (err instanceof Error && err.name !== "AbortError") {
          toast.error("发送消息失败");
        }
      } finally {
        setIsStreaming(false);
        abortRef.current = null;
      }
    },
    [
      activeConversationId,
      selectedModel,
      selectedProjectId,
      createConversation,
      refetchMessages,
    ]
  );

  const handleStop = () => {
    abortRef.current?.abort();
    setIsStreaming(false);
  };

  const handleNewConversation = () => {
    createConversation.mutate({
      title: "新对话",
      model: selectedModel,
      projectId: selectedProjectId || undefined,
    });
  };

  const handleDeleteConversation = async (id: string) => {
    try {
      await apiClient.delete(`/chat/conversations/${id}`);
      queryClient.invalidateQueries({ queryKey: ["chat-conversations"] });
      if (activeConversationId === id) {
        setActiveConversationId(null);
      }
      toast.success("对话已删除");
    } catch {
      toast.error("删除失败");
    }
  };

  return (
    <ErrorBoundary onRetry={() => refetchConversations()}>
      <div className="flex h-[calc(100vh-7rem)] -m-6 lg:-m-8">
        {/* 左侧对话列表 */}
        <div
          className={cn(
            "border-r border-border bg-card flex-shrink-0 flex flex-col transition-all duration-200",
            showSidebar ? "w-64" : "w-0 overflow-hidden border-r-0"
          )}
        >
          <div className="flex items-center justify-between p-3 border-b border-border">
            <span className="text-xs font-semibold">对话列表</span>
            <button
              onClick={handleNewConversation}
              className="flex items-center justify-center rounded-lg p-1.5 hover:bg-accent transition-colors"
              title="新建对话"
            >
              <Plus className="h-3.5 w-3.5" />
            </button>
          </div>

          {/* 搜索 */}
          <div className="p-2">
            <div className="relative">
              <Search className="absolute left-2.5 top-1/2 h-3 w-3 -translate-y-1/2 text-muted-foreground" />
              <input
                type="search"
                placeholder="搜索对话..."
                className="w-full rounded-lg border border-input bg-background pl-7 pr-2 py-1.5 text-xs outline-none focus:ring-2 focus:ring-ring"
              />
            </div>
          </div>

          {/* 对话列表 */}
          <div className="flex-1 overflow-y-auto p-1">
            {conversationsLoading ? (
              <div className="p-4">
                <LoadingSpinner size="sm" />
              </div>
            ) : !conversations?.length ? (
              <div className="flex flex-col items-center justify-center gap-2 py-8 px-4 text-center">
                <MessageSquare className="h-6 w-6 text-muted-foreground/30" />
                <p className="text-xs text-muted-foreground">暂无对话</p>
              </div>
            ) : (
              conversations.map((conv) => (
                <button
                  key={conv.id}
                  onClick={() => setActiveConversationId(conv.id)}
                  className={cn(
                    "flex items-center gap-2 w-full rounded-lg px-3 py-2 text-left text-xs transition-colors group",
                    activeConversationId === conv.id
                      ? "bg-accent text-accent-foreground"
                      : "hover:bg-accent/50"
                  )}
                >
                  <MessageSquare className="h-3.5 w-3.5 flex-shrink-0 text-muted-foreground" />
                  <div className="flex-1 min-w-0">
                    <p className="truncate font-medium">{conv.title}</p>
                    {conv.lastMessage && (
                      <p className="truncate text-[10px] text-muted-foreground">
                        {conv.lastMessage}
                      </p>
                    )}
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDeleteConversation(conv.id);
                    }}
                    className="opacity-0 group-hover:opacity-100 p-0.5 rounded hover:bg-destructive/10 text-muted-foreground hover:text-destructive transition-all"
                  >
                    <Trash2 className="h-3 w-3" />
                  </button>
                </button>
              ))
            )}
          </div>

          {/* 项目选择 */}
          <div className="p-3 border-t border-border">
            <div className="flex items-center gap-2 mb-2">
              <FolderOpen className="h-3 w-3 text-muted-foreground" />
              <span className="text-[10px] text-muted-foreground">
                上下文项目
              </span>
            </div>
            <select
              value={selectedProjectId}
              onChange={(e) => setSelectedProjectId(e.target.value)}
              className="w-full rounded-lg border border-input bg-background px-2 py-1.5 text-xs outline-none focus:ring-2 focus:ring-ring"
            >
              <option value="">无项目</option>
              {projects?.items?.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* 右侧聊天区域 */}
        <div className="flex-1 flex flex-col min-w-0">
          {/* 聊天顶栏 */}
          <div className="flex items-center justify-between h-10 px-4 border-b border-border bg-card flex-shrink-0">
            <div className="flex items-center gap-2">
              <button
                onClick={() => setShowSidebar(!showSidebar)}
                className="p-1 rounded hover:bg-accent text-muted-foreground hover:text-foreground transition-colors"
                title={showSidebar ? "收起侧边栏" : "展开侧边栏"}
              >
                <PanelLeft className="h-4 w-4" />
              </button>
              <Sparkles className="h-4 w-4 text-primary" />
              <span className="text-xs font-semibold">AI 创作对话</span>
            </div>
          </div>

          {/* 聊天内容 */}
          {!activeConversationId ? (
            <div className="flex-1 flex items-center justify-center">
              <div className="text-center space-y-4">
                <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-primary/5 mx-auto">
                  <Sparkles className="h-10 w-10 text-primary/30" />
                </div>
                <div>
                  <h2 className="text-lg font-semibold">AI 创作助手</h2>
                  <p className="mt-1 text-sm text-muted-foreground max-w-sm">
                    选择或创建一个对话，开始与AI协作创作游戏
                  </p>
                </div>
                <button
                  onClick={handleNewConversation}
                  className="inline-flex items-center gap-2 rounded-xl bg-primary px-6 py-3 text-sm font-medium text-primary-foreground shadow hover:bg-primary/90 transition-colors"
                >
                  <Plus className="h-4 w-4" />
                  开始新对话
                </button>

                {/* 快捷提示 */}
                <div className="grid gap-2 max-w-md mx-auto mt-6">
                  {[
                    "设计一个2D平台跳跃游戏",
                    "帮我创建一个RPG角色系统",
                    "生成一个解谜关卡的逻辑",
                    "为游戏添加粒子特效",
                  ].map((prompt) => (
                    <button
                      key={prompt}
                      onClick={() => {
                        createConversation.mutate({
                          title: prompt.slice(0, 50),
                          model: selectedModel,
                          projectId: selectedProjectId || undefined,
                        });
                      }}
                      className="text-left px-4 py-2.5 rounded-xl border border-border/50 hover:border-primary/30 hover:bg-accent/50 transition-all text-xs"
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <ChatInterface
              messages={messages}
              onSend={handleSend}
              isStreaming={isStreaming}
              onStop={handleStop}
              modelOptions={modelOptions}
              selectedModel={selectedModel}
              onModelChange={setSelectedModel}
              placeholder="描述你想要创作的游戏内容..."
            />
          )}
        </div>
      </div>
    </ErrorBoundary>
  );
}
