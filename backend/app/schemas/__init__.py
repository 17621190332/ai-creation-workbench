"""Schema 包 — 导入所有 Pydantic Schema。"""

from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.schemas.project import (
    ProjectCreate,
    ProjectListResponse,
    ProjectResponse,
    ProjectUpdate,
)
from app.schemas.game import (
    BuildLogResponse,
    BuildResponse,
    GameSettingsUpdate,
    SceneCreate,
    SceneResponse,
    SceneUpdate,
)
from app.schemas.asset import (
    AssetResponse,
    AssetUploadResponse,
    AssetVariantRequest,
)
from app.schemas.ai import (
    AIChatRequest,
    AIChatResponse,
    AIGenerateRequest,
    GenerationTaskResponse,
)

__all__ = [
    # Auth
    "RegisterRequest",
    "LoginRequest",
    "TokenResponse",
    "UserResponse",
    # Project
    "ProjectCreate",
    "ProjectUpdate",
    "ProjectResponse",
    "ProjectListResponse",
    # Game
    "SceneCreate",
    "SceneUpdate",
    "SceneResponse",
    "BuildResponse",
    "BuildLogResponse",
    "GameSettingsUpdate",
    # Asset
    "AssetResponse",
    "AssetUploadResponse",
    "AssetVariantRequest",
    # AI
    "AIGenerateRequest",
    "AIChatRequest",
    "AIChatResponse",
    "GenerationTaskResponse",
]
