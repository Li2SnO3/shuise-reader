"""水色读数 · Windows 桌面版（pywebview）

把仓库根目录的 H5 以本机 HTTP 方式载入 WebView2 窗口：
- 固定/记忆端口，保证 localStorage（批次、曲线、P0）能跨次启动保留；
- 只放行本机页面的摄像头请求，用于 H5 的批次二维码扫码；
- 不申请网络，照片不上传，和网页版一样全部在本机处理。
"""

from __future__ import annotations

import ctypes
import logging
import os
import socket
import sys
from pathlib import Path

import webview

APP_NAME = "ShuiseReader"
WINDOW_TITLE = "水色读数 · 水质快检"


def resource_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


APP_DIR = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / APP_NAME
APP_DIR.mkdir(parents=True, exist_ok=True)
PROFILE_DIR = APP_DIR / "webview"
PROFILE_DIR.mkdir(parents=True, exist_ok=True)
PORT_FILE = APP_DIR / "port.txt"


def _port_free(port: int) -> bool:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("127.0.0.1", port))
        return True
    except OSError:
        return False


def choose_port() -> int:
    """端口是 localStorage 的 origin 一部分，尽量沿用上次端口。"""
    try:
        saved = int(PORT_FILE.read_text(encoding="utf-8").strip())
        if 1024 <= saved <= 65535 and _port_free(saved):
            return saved
    except (OSError, ValueError):
        pass

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]

    try:
        PORT_FILE.write_text(str(port), encoding="utf-8")
    except OSError:
        pass
    return port


def allow_local_camera() -> None:
    """WebView2 默认不自动授予媒体权限；只允许本机 H5 页面使用摄像头。"""
    if sys.platform != "win32":
        return

    try:
        from webview.platforms import edgechromium  # type: ignore
        from Microsoft.Web.WebView2.Core import (  # type: ignore
            CoreWebView2PermissionKind,
            CoreWebView2PermissionState,
        )

        if getattr(edgechromium.EdgeChrome, "_shuise_camera_patched", False):
            return

        original_ready = edgechromium.EdgeChrome.on_webview_ready

        def on_webview_ready(self, sender, args):
            if getattr(args, "IsSuccess", False):
                try:
                    def on_permission_requested(_sender, event_args):
                        try:
                            if event_args.PermissionKind != CoreWebView2PermissionKind.Camera:
                                return
                            uri = str(event_args.Uri or "")
                            local = (
                                uri.startswith("http://127.0.0.1:")
                                or uri.startswith("http://localhost:")
                                or uri.startswith("http://127.0.0.1/")
                                or uri.startswith("http://localhost/")
                            )
                            event_args.State = (
                                CoreWebView2PermissionState.Allow
                                if local
                                else CoreWebView2PermissionState.Deny
                            )
                        except Exception:
                            logging.exception("处理 WebView2 摄像头权限失败")

                    sender.CoreWebView2.PermissionRequested += on_permission_requested
                except Exception:
                    logging.exception("挂接 WebView2 摄像头权限失败")

            original_ready(self, sender, args)

        edgechromium.EdgeChrome.on_webview_ready = on_webview_ready
        edgechromium.EdgeChrome._shuise_camera_patched = True
    except Exception:
        logging.exception("初始化摄像头权限补丁失败（其余功能可继续）")


def main() -> int:
    debug = "--debug" in sys.argv
    if debug:
        webview.settings["OPEN_DEVTOOLS_IN_DEBUG"] = True

    html_file = resource_dir() / "index.html"
    if not html_file.exists():
        raise FileNotFoundError("找不到 index.html（打包时需把它放进 exe 资源）")

    allow_local_camera()

    port = choose_port()
    webview.create_window(
        WINDOW_TITLE,
        url=str(html_file),
        width=1280,
        height=900,
        min_size=(1000, 700),
        background_color="#0b1220",
        text_select=True,
    )

    # http_server=True：本地文件经 http://127.0.0.1:<port>/ 提供；
    # 固定端口 + 持久 profile 才能保留 localStorage。
    webview.start(
        debug=debug,
        gui="edgechromium",
        http_server=True,
        http_port=port,
        private_mode=False,
        storage_path=str(PROFILE_DIR),
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # windowed exe 没有控制台，弹窗给出可读错误
        logging.exception("启动失败")
        if sys.platform == "win32":
            try:
                ctypes.windll.user32.MessageBoxW(
                    0,
                    "水色读数启动失败：\n" + str(exc)
                    + "\n\n请确认已安装 Microsoft Edge WebView2 Runtime。",
                    WINDOW_TITLE,
                    0x10,
                )
            except Exception:
                pass
        raise
