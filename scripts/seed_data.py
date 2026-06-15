#!/usr/bin/env python3
"""
AI创作工作台 - 种子数据脚本
生成演示用户、示例项目、场景和资产数据
"""

import uuid
import json
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Any

# ============================================
# 配置
# ============================================

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "ai_creation_workbench",
    "user": "postgres",
    "password": "postgres",
}

# 固定 UUID，便于引用
USER_DEMO_ID = "d0e0f0a0-b0c0-4000-a000-000000000001"
USER_ADMIN_ID = "a0b0c0d0-e0f0-4000-8000-000000000001"

PROJECT_PLATFORMER_ID = "10000000-0000-4000-8000-000000000001"
PROJECT_FPS_ID = "10000000-0000-4000-8000-000000000002"
PROJECT_STRATEGY_ID = "10000000-0000-4000-8000-000000000003"

SCENE_LEVEL1_ID = "20000000-0000-4000-8000-000000000001"
SCENE_LEVEL2_ID = "20000000-0000-4000-8000-000000000002"
SCENE_FPS_MAP_ID = "20000000-0000-4000-8000-000000000003"

ASSET_PLAYER_SPRITE_ID = "30000000-0000-4000-8000-000000000001"
ASSET_TILESET_ID = "30000000-0000-4000-8000-000000000002"
ASSET_ENEMY_MODEL_ID = "30000000-0000-4000-8000-000000000003"
ASSET_WEAPON_ID = "30000000-0000-4000-8000-000000000004"

NOW = datetime.now(timezone.utc)


def hash_password(password: str) -> str:
    """简单的密码哈希（生产环境请使用 bcrypt/argon2）"""
    return hashlib.sha256(password.encode()).hexdigest()


def generate_insert_sql() -> str:
    """生成所有种子数据的 SQL 语句"""

    statements: list[str] = []

    # ----------------------------------------
    # 用户数据
    # ----------------------------------------
    statements.append("-- 用户数据")
    statements.append(f"""
INSERT INTO users (id, username, email, password_hash, display_name, role, created_at, updated_at)
VALUES
(
    '{USER_ADMIN_ID}',
    'admin',
    'admin@aiworkbench.local',
    '{hash_password("admin123")}',
    '系统管理员',
    'admin',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{USER_DEMO_ID}',
    'demo_user',
    'demo@aiworkbench.local',
    '{hash_password("demo123")}',
    '创意开发者',
    'user',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{uuid.uuid4()}',
    'artist_lee',
    'lee@example.com',
    '{hash_password("lee123")}',
    '美术李',
    'user',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{uuid.uuid4()}',
    'designer_wang',
    'wang@example.com',
    '{hash_password("wang123")}',
    '策划王',
    'user',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
)
ON CONFLICT (username) DO NOTHING;
""")

    # ----------------------------------------
    # 项目数据
    # ----------------------------------------
    statements.append("-- 项目数据")
    statements.append(f"""
INSERT INTO projects (id, user_id, name, description, game_type, engine, engine_version, template_id, status, config, created_at, updated_at)
VALUES
(
    '{PROJECT_PLATFORMER_ID}',
    '{USER_DEMO_ID}',
    '像素冒险家',
    '一个经典的2D平台跳跃游戏，玩家控制角色穿越各种关卡，收集金币并击败敌人。',
    'platformer',
    'godot',
    '4.3',
    '2d/platformer',
    'active',
    '{json.dumps({
        "resolution": {"width": 1920, "height": 1080},
        "pixel_art": True,
        "tile_size": 16,
        "features": ["double_jump", "dash", "wall_slide"],
        "theme": "pixel_forest"
    })}',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{PROJECT_FPS_ID}',
    '{USER_DEMO_ID}',
    '未来战士',
    '快节奏的3D第一人称射击游戏，玩家在科幻世界中与外星入侵者战斗。',
    'fps',
    'godot',
    '4.3',
    '3d/fps',
    'active',
    '{json.dumps({
        "resolution": {"width": 1920, "height": 1080},
        "fov": 90,
        "features": ["sprint", "crouch", "aim_down_sights"],
        "theme": "sci_fi"
    })}',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{PROJECT_STRATEGY_ID}',
    '{uuid.uuid4()}',
    '星际征服',
    '回合制策略游戏，玩家在银河系中建立帝国，管理资源并征服星系。',
    'strategy',
    'godot',
    '4.3',
    '2d/topdown',
    'draft',
    '{json.dumps({
        "resolution": {"width": 1920, "height": 1080},
        "grid_size": 32,
        "features": ["turn_based", "resource_management", "tech_tree"],
        "theme": "space"
    })}',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
)
ON CONFLICT (id) DO NOTHING;
""")

    # ----------------------------------------
    # 场景数据
    # ----------------------------------------
    statements.append("-- 场景数据")
    statements.append(f"""
INSERT INTO scenes (id, project_id, name, scene_type, description, scene_data, order_index, created_at, updated_at)
VALUES
(
    '{SCENE_LEVEL1_ID}',
    '{PROJECT_PLATFORMER_ID}',
    'Level 1 - 翠绿森林',
    '2d',
    '第一个关卡，玩家在森林中学习基本操作',
    '{json.dumps({
        "background": "forest_bg",
        "tilemap": "forest_tileset",
        "bgm": "forest_theme",
        "enemies": [
            {"type": "slime", "count": 5, "positions": [[100, 200], [300, 200], [500, 200], [700, 200], [900, 200]]}
        ],
        "collectibles": [
            {"type": "coin", "count": 20},
            {"type": "health_potion", "count": 2}
        ],
        "spawn_point": [50, 180]
    })}',
    1,
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{SCENE_LEVEL2_ID}',
    '{PROJECT_PLATFORMER_ID}',
    'Level 2 - 地下洞穴',
    '2d',
    '地下洞穴关卡，引入飞行敌人和陷阱',
    '{json.dumps({
        "background": "cave_bg",
        "tilemap": "cave_tileset",
        "bgm": "cave_theme",
        "enemies": [
            {"type": "bat", "count": 8},
            {"type": "slime_boss", "count": 1, "position": [800, 200]}
        ],
        "traps": [
            {"type": "spike", "count": 10},
            {"type": "falling_rock", "count": 3}
        ],
        "collectibles": [
            {"type": "coin", "count": 30},
            {"type": "key", "count": 1}
        ],
        "spawn_point": [50, 180]
    })}',
    2,
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{SCENE_FPS_MAP_ID}',
    '{PROJECT_FPS_ID}',
    '地图 - 废弃空间站',
    '3d',
    'FPS游戏的第一张地图，设定在废弃的空间站中',
    '{json.dumps({
        "map": "space_station_01",
        "skybox": "space_nebula",
        "ambient_light": {"r": 0.1, "g": 0.1, "b": 0.2},
        "enemies": [
            {"type": "alien_grunt", "count": 10, "patrol_routes": [[0, 0, 0], [10, 0, 10], [0, 0, 10]]},
            {"type": "alien_elite", "count": 3}
        ],
        "pickups": [
            {"type": "health_pack", "count": 5},
            {"type": "ammo", "count": 10},
            {"type": "armor", "count": 2}
        ],
        "spawn_point": [0, 1.5, 0]
    })}',
    1,
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
)
ON CONFLICT (id) DO NOTHING;
""")

    # ----------------------------------------
    # 资产数据
    # ----------------------------------------
    statements.append("-- 资产数据")
    statements.append(f"""
INSERT INTO assets (id, project_id, scene_id, name, asset_type, sub_type, file_path, file_size, mime_type, thumbnail_url, source, generation_prompt, generation_params, status, created_at, updated_at)
VALUES
(
    '{ASSET_PLAYER_SPRITE_ID}',
    '{PROJECT_PLATFORMER_ID}',
    '{SCENE_LEVEL1_ID}',
    'player_character',
    'image',
    'sprite_sheet',
    '/assets/projects/pixel_adventurer/sprites/player.png',
    65536,
    'image/png',
    '/assets/projects/pixel_adventurer/sprites/player_thumb.png',
    'ai_generated',
    'A cute pixel art character for a 2D platformer, 32x32 pixels per frame, 8 frames for idle/run/jump animations',
    '{json.dumps({"model": "flux", "steps": 30, "cfg": 7.5, "width": 256, "height": 64})}',
    'completed',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{ASSET_TILESET_ID}',
    '{PROJECT_PLATFORMER_ID}',
    '{SCENE_LEVEL1_ID}',
    'forest_tileset',
    'image',
    'tileset',
    '/assets/projects/pixel_adventurer/tilesets/forest.png',
    131072,
    'image/png',
    '/assets/projects/pixel_adventurer/tilesets/forest_thumb.png',
    'ai_generated',
    'A complete forest-themed pixel art tileset for a 2D platformer, 16x16 tiles, includes ground, platforms, decorations',
    '{json.dumps({"model": "flux", "steps": 30, "cfg": 7.5, "width": 256, "height": 256})}',
    'completed',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{ASSET_ENEMY_MODEL_ID}',
    '{PROJECT_FPS_ID}',
    '{SCENE_FPS_MAP_ID}',
    'alien_grunt_model',
    'model',
    'character',
    '/assets/projects/future_warrior/models/alien_grunt.glb',
    2097152,
    'model/gltf-binary',
    '/assets/projects/future_warrior/models/alien_grunt_thumb.png',
    'ai_generated',
    'A low-poly sci-fi alien soldier model for a 3D FPS game, with rigging and basic animations',
    '{json.dumps({"model": "meshy", "poly_count": 5000, "format": "glb"})}',
    'completed',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
),
(
    '{ASSET_WEAPON_ID}',
    '{PROJECT_FPS_ID}',
    '{SCENE_FPS_MAP_ID}',
    'plasma_rifle',
    'model',
    'weapon',
    '/assets/projects/future_warrior/models/plasma_rifle.glb',
    1048576,
    'model/gltf-binary',
    '/assets/projects/future_warrior/models/plasma_rifle_thumb.png',
    'ai_generated',
    'A futuristic plasma rifle weapon model for a 3D FPS game, low-poly with detailed textures',
    '{json.dumps({"model": "meshy", "poly_count": 2000, "format": "glb"})}',
    'processing',
    '{NOW.isoformat()}',
    '{NOW.isoformat()}'
)
ON CONFLICT (id) DO NOTHING;
""")

    # ----------------------------------------
    # 生成任务数据
    # ----------------------------------------
    statements.append("-- 生成任务数据")
    task_completed = (NOW - timedelta(hours=2)).isoformat()
    task_processing = (NOW - timedelta(minutes=30)).isoformat()
    statements.append(f"""
INSERT INTO generation_tasks (id, user_id, project_id, asset_id, task_type, model, prompt, negative_prompt, params, priority, status, progress, result, started_at, completed_at, created_at, updated_at)
VALUES
(
    '{uuid.uuid4()}',
    '{USER_DEMO_ID}',
    '{PROJECT_PLATFORMER_ID}',
    '{ASSET_PLAYER_SPRITE_ID}',
    'image_generation',
    'flux',
    'A cute pixel art character for a 2D platformer, 32x32 pixels per frame, 8 frames for idle/run/jump animations',
    'blurry, realistic, 3D, low quality',
    '{json.dumps({"width": 256, "height": 64, "steps": 30, "cfg": 7.5})}',
    10,
    'completed',
    100,
    '{json.dumps({"output_url": "/assets/generated/player_character_001.png"})}',
    '{task_completed}',
    '{task_completed}',
    '{task_completed}',
    '{task_completed}'
),
(
    '{uuid.uuid4()}',
    '{USER_DEMO_ID}',
    '{PROJECT_FPS_ID}',
    '{ASSET_WEAPON_ID}',
    'model_generation',
    'meshy',
    'A futuristic plasma rifle weapon model for a 3D FPS game, low-poly with detailed textures',
    'organic, organic shapes, low quality',
    '{json.dumps({"poly_count": 2000, "format": "glb"})}',
    5,
    'processing',
    45,
    '{json.dumps({})}',
    '{task_processing}',
    NULL,
    '{task_processing}',
    '{task_processing}'
)
ON CONFLICT (id) DO NOTHING;
""")

    # ----------------------------------------
    # 对话数据
    # ----------------------------------------
    statements.append("-- 对话数据")
    conv_time = (NOW - timedelta(days=1)).isoformat()
    statements.append(f"""
INSERT INTO conversations (id, user_id, project_id, title, model, system_prompt, created_at, updated_at)
VALUES
(
    '{uuid.uuid4()}',
    '{USER_DEMO_ID}',
    '{PROJECT_PLATFORMER_ID}',
    '像素冒险家 - 游戏设计讨论',
    'qwen3',
    '你是一个专业的游戏开发助手，专注于2D平台跳跃游戏的设计和实现。请提供具体的代码示例和设计建议。',
    '{conv_time}',
    '{conv_time}'
)
ON CONFLICT (id) DO NOTHING;
""")

    return "\n".join(statements)


def generate_python_data() -> dict[str, Any]:
    """生成 Python 数据结构（可用于直接导入到应用）"""

    return {
        "users": [
            {
                "id": USER_DEMO_ID,
                "username": "demo_user",
                "email": "demo@aiworkbench.local",
                "display_name": "创意开发者",
                "role": "user",
            }
        ],
        "projects": [
            {
                "id": PROJECT_PLATFORMER_ID,
                "user_id": USER_DEMO_ID,
                "name": "像素冒险家",
                "description": "一个经典的2D平台跳跃游戏",
                "game_type": "platformer",
                "engine": "godot",
                "engine_version": "4.3",
                "template_id": "2d/platformer",
                "status": "active",
                "config": {
                    "resolution": {"width": 1920, "height": 1080},
                    "pixel_art": True,
                    "tile_size": 16,
                    "features": ["double_jump", "dash", "wall_slide"],
                    "theme": "pixel_forest",
                },
            },
            {
                "id": PROJECT_FPS_ID,
                "user_id": USER_DEMO_ID,
                "name": "未来战士",
                "description": "快节奏的3D第一人称射击游戏",
                "game_type": "fps",
                "engine": "godot",
                "engine_version": "4.3",
                "template_id": "3d/fps",
                "status": "active",
                "config": {
                    "resolution": {"width": 1920, "height": 1080},
                    "fov": 90,
                    "features": ["sprint", "crouch", "aim_down_sights"],
                    "theme": "sci_fi",
                },
            },
            {
                "id": PROJECT_STRATEGY_ID,
                "user_id": USER_DEMO_ID,
                "name": "星际征服",
                "description": "回合制策略游戏",
                "game_type": "strategy",
                "engine": "godot",
                "engine_version": "4.3",
                "template_id": "2d/topdown",
                "status": "draft",
                "config": {
                    "resolution": {"width": 1920, "height": 1080},
                    "grid_size": 32,
                    "features": ["turn_based", "resource_management", "tech_tree"],
                    "theme": "space",
                },
            },
        ],
        "scenes": [
            {
                "id": SCENE_LEVEL1_ID,
                "project_id": PROJECT_PLATFORMER_ID,
                "name": "Level 1 - 翠绿森林",
                "scene_type": "2d",
                "description": "第一个关卡，玩家在森林中学习基本操作",
                "scene_data": {
                    "background": "forest_bg",
                    "tilemap": "forest_tileset",
                    "enemies": [{"type": "slime", "count": 5}],
                    "collectibles": [{"type": "coin", "count": 20}],
                    "spawn_point": [50, 180],
                },
                "order_index": 1,
            }
        ],
        "assets": [
            {
                "id": ASSET_PLAYER_SPRITE_ID,
                "project_id": PROJECT_PLATFORMER_ID,
                "name": "player_character",
                "asset_type": "image",
                "sub_type": "sprite_sheet",
                "source": "ai_generated",
                "status": "completed",
            }
        ],
    }


def main():
    """主函数：生成种子数据 SQL 并写入文件"""

    sql_output = generate_insert_sql()

    # 写入 SQL 文件
    sql_path = "/workspace/ai-creation-workbench/scripts/seed_data.sql"
    with open(sql_path, "w", encoding="utf-8") as f:
        f.write("-- ============================================\n")
        f.write("-- AI创作工作台 - 种子数据\n")
        f.write("-- 自动生成于: " + NOW.strftime("%Y-%m-%d %H:%M:%S") + "\n")
        f.write("-- ============================================\n\n")
        f.write("BEGIN;\n\n")
        f.write(sql_output)
        f.write("\nCOMMIT;\n")

    print(f"[OK] 种子数据 SQL 已生成: {sql_path}")

    # 写入 Python 数据文件（JSON 格式）
    python_data = generate_python_data()
    json_path = "/workspace/ai-creation-workbench/scripts/seed_data.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(python_data, f, ensure_ascii=False, indent=2)

    print(f"[OK] 种子数据 JSON 已生成: {json_path}")

    # 打印摘要
    print(f"\n数据摘要:")
    print(f"  - 用户: {len(python_data['users'])} 条")
    print(f"  - 项目: {len(python_data['projects'])} 条")
    print(f"  - 场景: {len(python_data['scenes'])} 条")
    print(f"  - 资产: {len(python_data['assets'])} 条")


if __name__ == "__main__":
    main()
