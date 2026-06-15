"""WebSocket接口 — 编辑器实时同步和游戏预览通信。"""

import uuid
import json
from typing import Dict, Set

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()

# 连接管理器
# key: project_id -> set of WebSocket connections
editor_connections: Dict[uuid.UUID, Set[WebSocket]] = {}
preview_connections: Dict[uuid.UUID, Set[WebSocket]] = {}


def _add_connection(pool: Dict[uuid.UUID, Set[WebSocket]], project_id: uuid.UUID, ws: WebSocket):
    """添加WebSocket连接到连接池。"""
    if project_id not in pool:
        pool[project_id] = set()
    pool[project_id].add(ws)


def _remove_connection(pool: Dict[uuid.UUID, Set[WebSocket]], project_id: uuid.UUID, ws: WebSocket):
    """从连接池移除WebSocket连接。"""
    if project_id in pool:
        pool[project_id].discard(ws)
        if not pool[project_id]:
            del pool[project_id]


async def _broadcast(pool: Dict[uuid.UUID, Set[WebSocket]], project_id: uuid.UUID, message: dict, exclude: WebSocket | None = None):
    """向项目内的所有连接广播消息。"""
    if project_id not in pool:
        return
    disconnected = set()
    for ws in pool[project_id]:
        if ws is exclude:
            continue
        try:
            await ws.send_json(message)
        except Exception:
            disconnected.add(ws)
    # 清理断开的连接
    for ws in disconnected:
        pool[project_id].discard(ws)
    if project_id in pool and not pool[project_id]:
        del pool[project_id]


@router.websocket("/projects/{project_id}/editor")
async def editor_websocket(websocket: WebSocket, project_id: uuid.UUID):
    """编辑器实时同步 WebSocket。

    消息格式:
        {"type": "cursor_update", "position": {...}}
        {"type": "scene_update", "data": {...}}
        {"type": "text_change", "content": "...", "offset": 0}

    服务端会将该消息广播给同一项目下的其他编辑器连接。
    """
    await websocket.accept()
    _add_connection(editor_connections, project_id, websocket)

    # 通知其他用户有新连接
    await _broadcast(
        editor_connections,
        project_id,
        {"type": "peer_connected", "peer_count": len(editor_connections.get(project_id, set()))},
        exclude=websocket,
    )

    try:
        while True:
            data = await websocket.receive_json()

            # 附加发送者信息
            message = {
                **data,
                "sender_id": str(id(websocket)),
                "timestamp": None,  # 客户端可自行添加
            }

            # 广播给同项目的其他连接
            await _broadcast(editor_connections, project_id, message, exclude=websocket)

    except WebSocketDisconnect:
        _remove_connection(editor_connections, project_id, websocket)

        # 通知其他用户有连接断开
        await _broadcast(
            editor_connections,
            project_id,
            {"type": "peer_disconnected", "peer_count": len(editor_connections.get(project_id, set()))},
        )
    except Exception:
        _remove_connection(editor_connections, project_id, websocket)


@router.websocket("/projects/{project_id}/preview")
async def preview_websocket(websocket: WebSocket, project_id: uuid.UUID):
    """游戏预览通信 WebSocket。

    用于运行中的游戏与后端进行双向通信。

    消息格式:
        客户端 -> 服务端:
            {"type": "game_event", "event": "player_move", "data": {...}}
            {"type": "save_state", "state": {...}}

        服务端 -> 客户端:
            {"type": "preview_command", "command": "reload"}
            {"type": "broadcast", "data": {...}}
    """
    await websocket.accept()
    _add_connection(preview_connections, project_id, websocket)

    try:
        while True:
            data = await websocket.receive_json()

            message_type = data.get("type", "")

            if message_type == "save_state":
                # 保存游戏状态（后续可持久化到数据库）
                await websocket.send_json({
                    "type": "state_saved",
                    "status": "ok",
                    "message": "游戏状态已保存",
                })

            elif message_type == "game_event":
                # 广播游戏事件给同项目的其他预览连接
                await _broadcast(
                    preview_connections,
                    project_id,
                    {"type": "game_event_broadcast", "event": data.get("event"), "data": data.get("data")},
                    exclude=websocket,
                )

            else:
                # 未知消息类型，回显确认
                await websocket.send_json({
                    "type": "ack",
                    "original_type": message_type,
                    "message": "消息已接收",
                })

    except WebSocketDisconnect:
        _remove_connection(preview_connections, project_id, websocket)
    except Exception:
        _remove_connection(preview_connections, project_id, websocket)
