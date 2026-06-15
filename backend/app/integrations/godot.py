"""Godot 引擎集成 - 无头模式客户端。"""

from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any, Optional

from app.config import settings


class GodotHeadlessClient:
    """Godot 4.x 无头模式客户端。

    通过子进程调用 Godot 命令行完成项目创建、脚本验证、Web 导出。
    """

    TEMPLATES_DIR = os.environ.get(
        "GODOT_TEMPLATES_DIR", "/app/ai-services/godot/templates/"
    )
    PROJECTS_DIR = os.environ.get(
        "GODOT_PROJECTS_DIR", "/tmp/godot_projects/"
    )

    def __init__(self, binary_path: str | None = None) -> None:
        self.binary = binary_path or settings.GODOT_SERVER_PATH or "godot"
        os.makedirs(self.PROJECTS_DIR, exist_ok=True)

    # ------------------------------------------------------------------
    # 健康检查
    # ------------------------------------------------------------------

    async def check_godot_available(self) -> bool:
        """检查 Godot 是否可用。"""
        try:
            proc = await asyncio.create_subprocess_exec(
                self.binary, "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=10)
            return proc.returncode == 0 and stdout.strip() != b""
        except Exception:
            return False

    async def get_version(self) -> str | None:
        """获取 Godot 版本字符串。"""
        try:
            proc = await asyncio.create_subprocess_exec(
                self.binary, "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=10)
            if proc.returncode == 0:
                return stdout.decode("utf-8", errors="replace").strip()
            return None
        except Exception:
            return None

    # ------------------------------------------------------------------
    # 项目路径工具
    # ------------------------------------------------------------------

    def _project_dir(self, project_id: str) -> str:
        return os.path.join(self.PROJECTS_DIR, project_id)

    def _project_file(self, project_id: str) -> str:
        return os.path.join(self._project_dir(project_id), "project.godot")

    # ------------------------------------------------------------------
    # 项目创建
    # ------------------------------------------------------------------

    async def create_project(
        self,
        project_id: str,
        project_name: str,
        game_type: str = "2d",
        template: str | None = None,
    ) -> dict:
        """创建 Godot 项目。

        生成 project.godot 配置文件，并从模板目录复制初始资源。
        """
        project_dir = self._project_dir(project_id)
        os.makedirs(project_dir, exist_ok=True)

        # 生成 project.godot
        renderer = "Forward+" if game_type == "3d" else "Compatibility"
        config = self._build_project_config(project_name, renderer)

        project_file = self._project_file(project_id)
        with open(project_file, "w", encoding="utf-8") as fh:
            fh.write(config)

        # 创建默认场景目录
        for sub in ("scenes", "scripts", "assets", "exports"):
            os.makedirs(os.path.join(project_dir, sub), exist_ok=True)

        # 复制模板（如果指定了模板名）
        template_dir = os.path.join(self.TEMPLATES_DIR, template) if template else None
        if template_dir and os.path.isdir(template_dir):
            await self._copy_template(template_dir, project_dir)

        # 创建占位 main.tscn（如果模板未提供）
        main_scene = os.path.join(project_dir, "scenes", "main.tscn")
        if not os.path.isfile(main_scene):
            with open(main_scene, "w", encoding="utf-8") as fh:
                fh.write(self._minimal_main_scene(game_type))

        return {
            "project_id": project_id,
            "project_name": project_name,
            "project_dir": project_dir,
            "game_type": game_type,
            "status": "created",
        }

    @staticmethod
    def _build_project_config(name: str, renderer: str) -> str:
        return f"""; Engine configuration file.
; It's best edited using the editor UI and not directly,
; since the parameters that go here are not obvious.

[application]

config/name="{name}"
config/features=PackedStringArray("4.4")
run/main_scene="res://scenes/main.tscn"

[rendering]

renderer/rendering_method="{renderer}"
textures/vram_compression/import_etc2_astc=true

[input_devices]

pointing/emulate_touch_from_mouse=true

[display]

window/size/viewport_width=1280
window/size/viewport_height=720
window/stretch/mode="canvas_items"
"""

    @staticmethod
    def _minimal_main_scene(game_type: str) -> str:
        node_type = "Node2D" if game_type == "2d" else "Node3D"
        return f"""[gd_scene load_steps=1 format=3]

[node name="Main" type="{node_type}"]
"""

    async def _copy_template(self, src: str, dst: str) -> None:
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, shutil.copytree, src, dst, dirs_exist_ok=True)

    # ------------------------------------------------------------------
    # 脚本验证
    # ------------------------------------------------------------------

    async def validate_script(self, script_content: str) -> dict:
        """使用 Godot 命令行验证 GDScript 语法。

        将脚本写入临时文件，使用 --headless --check-only 或 --script 验证。
        """
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".gd", delete=False, encoding="utf-8"
        ) as tmp:
            tmp.write(script_content)
            script_path = tmp.name

        try:
            return await self._run_validation(script_path)
        finally:
            try:
                os.unlink(script_path)
            except OSError:
                pass

    async def _run_validation(self, script_path: str) -> dict:
        """执行 Godot 脚本验证。"""
        try:
            proc = await asyncio.create_subprocess_exec(
                self.binary,
                "--headless",
                "--script",
                script_path,
                "--quit",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)

            stdout_str = stdout.decode("utf-8", errors="replace")
            stderr_str = stderr.decode("utf-8", errors="replace")

            errors = self._parse_gdscript_errors(stdout_str + stderr_str)

            return {
                "valid": proc.returncode == 0 and len(errors) == 0,
                "errors": errors,
                "stdout": stdout_str[:2000],
                "stderr": stderr_str[:2000],
            }
        except asyncio.TimeoutError:
            return {"valid": False, "errors": ["验证超时"], "stdout": "", "stderr": ""}
        except FileNotFoundError:
            return {"valid": False, "errors": [f"Godot 可执行文件未找到: {self.binary}"], "stdout": "", "stderr": ""}
        except Exception as exc:
            return {"valid": False, "errors": [str(exc)], "stdout": "", "stderr": ""}

    @staticmethod
    def _parse_gdscript_errors(output: str) -> list[str]:
        errors: list[str] = []
        # 匹配 Godot 错误格式: "SCRIPT ERROR:" 或 "Parse Error:" 等
        for line in output.splitlines():
            line = line.strip()
            if not line:
                continue
            if any(kw in line for kw in ("SCRIPT ERROR:", "Parse Error:", "ERROR:", "Error:")):
                errors.append(line)
        return errors

    # ------------------------------------------------------------------
    # Web 导出
    # ------------------------------------------------------------------

    async def build_web_export(self, project_id: str) -> dict:
        """构建 Godot 项目 Web 导出。

        需要项目已存在 export_presets.cfg。
        """
        project_dir = self._project_dir(project_id)
        project_file = self._project_file(project_id)

        if not os.path.isfile(project_file):
            raise FileNotFoundError(f"项目不存在: {project_file}")

        # 确保导出预设存在
        presets_file = os.path.join(project_dir, "export_presets.cfg")
        if not os.path.isfile(presets_file):
            await self._generate_export_presets(project_dir, project_id)

        export_dir = os.path.join(project_dir, "exports", "web")
        os.makedirs(export_dir, exist_ok=True)

        try:
            proc = await asyncio.create_subprocess_exec(
                self.binary,
                "--headless",
                "--path", project_dir,
                "--export-release", "HTML5",
                os.path.join(export_dir, "index.html"),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=120)

            stdout_str = stdout.decode("utf-8", errors="replace")
            stderr_str = stderr.decode("utf-8", errors="replace")

            success = proc.returncode == 0

            return {
                "project_id": project_id,
                "success": success,
                "export_dir": export_dir,
                "stdout": stdout_str[:2000],
                "stderr": stderr_str[:2000],
                "files": self._list_export_files(export_dir) if success else [],
            }
        except asyncio.TimeoutError:
            return {
                "project_id": project_id,
                "success": False,
                "export_dir": export_dir,
                "stdout": "",
                "stderr": "导出超时（120秒）",
                "files": [],
            }
        except Exception as exc:
            return {
                "project_id": project_id,
                "success": False,
                "export_dir": export_dir,
                "stdout": "",
                "stderr": str(exc),
                "files": [],
            }

    async def _generate_export_presets(self, project_dir: str, project_id: str) -> None:
        presets_path = os.path.join(project_dir, "export_presets.cfg")
        content = f"""[preset.0]

name="HTML5"
platform="Web"
runnable=true
dedicated_server=false
custom_features=""
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="exports/web/index.html"
patches=PackedStringArray()
encryption_include_filters=""
encryption_exclude_filters=""
seed=0
script_encryption_key=""

[preset.0.options]

custom_template/debug=""
custom_template/release=""
variant/extensions_support=false
vram_texture_compression/for_desktop=true
vram_texture_compression/for_mobile=false
html/export_icon=true
html/custom_html_shell=""
html/head_include=""
html/canvas_resize_policy=2
html/focus_canvas_on_start=true
html/experimental_virtual_keyboard=false
progressive_web_app/enabled=false
progressive_web_app/offline_page=""
progressive_web_app/display=1
progressive_web_app/orientation=0
progressive_web_app/icon_144x144=""
progressive_web_app/icon_180x180=""
progressive_web_app/icon_512x512=""
progressive_web_app/background_color=Color(0, 0, 0, 1)
"""
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            None,
            lambda: Path(presets_path).write_text(content, encoding="utf-8"),
        )

    @staticmethod
    def _list_export_files(export_dir: str) -> list[str]:
        files: list[str] = []
        try:
            for root, _, filenames in os.walk(export_dir):
                for fn in filenames:
                    rel = os.path.relpath(os.path.join(root, fn), export_dir)
                    files.append(rel)
        except OSError:
            pass
        return files


# 单例
godot_client = GodotHeadlessClient()
