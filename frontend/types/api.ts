// 用户相关类型
export interface User {
  id: string;
  email: string;
  name: string;
  avatar: string;
  token: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
}

export interface AuthResponse {
  user: User;
  token: string;
}

// 项目相关类型
export type ProjectType = "text" | "image" | "video" | "audio";

export type ProjectStatus =
  | "draft"
  | "generating"
  | "completed"
  | "failed";

export interface Project {
  id: string;
  title: string;
  description?: string;
  type: ProjectType;
  status: ProjectStatus;
  userId: string;
  createdAt: string;
  updatedAt: string;
  metadata?: Record<string, unknown>;
}

export interface CreateProjectRequest {
  title: string;
  description?: string;
  type: ProjectType;
  metadata?: Record<string, unknown>;
}

// 通用API响应
export interface ApiResponse<T = unknown> {
  success: boolean;
  data: T;
  message?: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

export interface ApiErrorResponse {
  success: false;
  message: string;
  code?: string;
  details?: Record<string, string[]>;
}

// 仪表盘统计
export interface DashboardStats {
  totalProjects: number;
  monthlyCreations: number;
  inProgress: number;
  completed: number;
}

// 游戏项目相关类型
export type GameType = "2d" | "2.5d" | "3d";

export type GameGenre =
  | "platformer"
  | "rpg"
  | "puzzle"
  | "action"
  | "shooter"
  | "strategy"
  | "simulation"
  | "adventure"
  | "sports"
  | "racing";

export type GameProjectStatus =
  | "draft"
  | "in_progress"
  | "completed"
  | "archived";

export interface GameProject {
  id: string;
  title: string;
  description?: string;
  thumbnail?: string;
  gameType: GameType;
  genre: GameGenre;
  status: GameProjectStatus;
  userId: string;
  createdAt: string;
  updatedAt: string;
  sceneCount?: number;
  metadata?: Record<string, unknown>;
}

export interface CreateGameProjectRequest {
  title: string;
  description?: string;
  gameType: GameType;
  genre: GameGenre;
  aiPrompt?: string;
}

export interface SceneNode {
  id: string;
  name: string;
  type: string;
  children: SceneNode[];
  properties: Record<string, unknown>;
  isExpanded?: boolean;
}

export interface GameAsset {
  id: string;
  name: string;
  type: "image" | "sprite" | "texture" | "audio" | "3d_model";
  url: string;
  thumbnailUrl?: string;
  size: number;
  projectId?: string;
  createdAt: string;
  updatedAt: string;
}

export interface BuildRecord {
  id: string;
  projectId: string;
  version: string;
  status: "building" | "success" | "failed";
  platform: string;
  size?: number;
  createdAt: string;
  duration?: number;
}

export interface GameParams {
  speed: number;
  gravity: number;
  lives: number;
  difficulty: number;
  volume: number;
  playerScale: number;
  jumpForce: number;
  moveSpeed: number;
  [key: string]: number;
}

export interface ChatConversation {
  id: string;
  title: string;
  model: string;
  projectId?: string;
  lastMessage?: string;
  createdAt: string;
  updatedAt: string;
}

export interface ChatMessage {
  id: string;
  conversationId: string;
  role: "user" | "assistant" | "system";
  content: string;
  model?: string;
  timestamp: string;
}

// 通知类型
export interface AppNotification {
  id: string;
  title: string;
  message: string;
  type: "info" | "success" | "warning" | "error";
  read: boolean;
  createdAt: string;
}
