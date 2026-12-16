# 水色读数 · Windows 桌面版

用 [pywebview](https://pywebview.flowrl.com/)（WebView2）把根目录的 H5 包成一个 Windows 窗口程序。

## 成品

`dist/ShuiseReader.exe`（单文件，首次启动会解压到临时目录）。

## 使用

1. 双击 `ShuiseReader.exe`。
2. 首次启动会自动复用/记忆一个本地端口（存在 `%LOCALAPPDATA%\ShuiseReader\port.txt`），这样浏览器存储里的批次、基准、曲线能保留。
3. 拍卡：点「选择照片」，用系统相机/相册导入，再点四角标定。
4. 扫批次二维码：点「扫码导入」；Windows 首次可能会向系统请求摄像头权限。扫码用电脑摄像头。
5. 扫码失败时，仍可「导入 JSON 文件」。

## 依赖

- Windows 10/11
- Microsoft Edge WebView2 Runtime（绝大多数 Win10/11 已自带；没有时请从微软官网安装）
- 摄像头仅用于扫批次二维码；不需要联网，照片/批次数据都不出本机

## 开发/重新打包

```powershell
cd desktop
.\build.ps1
```

或手动：

```powershell
pip install -r requirements.txt
python -m PyInstaller --noconfirm --clean --onefile --windowed --name ShuiseReader `
  --icon app.ico `
  --add-data "..\index.html;." `
  --add-data "..\manifest.webmanifest;." `
  --add-data "..\icon-192.png;." `
  --add-data "..\icon-512.png;." `
  --add-data "web\sw.js;." `
  app.py
```

说明：

- 桌面版不打包网页版 `sw.js`，改用 `web/sw.js` 空壳；H5 本身在 exe 内，不需要离线缓存。
- 本地 HTTP 端口必须是固定/可复用的，因为 localStorage 按 origin 保存；`app.py` 会沿用上次端口。
- 摄像头权限通过 WebView2 的 `PermissionRequested` 只放行 `http://127.0.0.1` / `localhost` 来源。
- H5 的「导出扫码 JSON」仍然只是导出 JSON 文本；二维码需要用 README 里的 Python `qrcode` 示例另行生成。
