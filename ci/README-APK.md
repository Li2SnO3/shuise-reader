# APK 怎么来的

本仓库的 APK 由 **GitHub Actions 云端编译**，本机不需要 JDK / Android SDK / Gradle。

工作流文件只有一个，就是 `.github/workflows/build-apk.yml`（本目录不再放副本，避免两份不一致）。

## 触发方式

| 方式 | 结果 |
|---|---|
| push 到 `main`，且改动涉及 `index.html` / `sw.js` / `manifest.webmanifest` / `icon-*.png` / `android/**` | 编译出 APK，作为 Artifact `shuise-apk` 保留 |
| Actions 页面手动 **Run workflow** | 编译 + 创建 GitHub Release，APK 挂在 Release 上可直接下载 |
| push `v*` 标签 | 同上 |

Release 页地址：`https://github.com/Li2SnO3/shuise-reader/releases/latest`

## 签名

用固定密钥签名，所以**后装的版本可以直接覆盖升级**，不用卸载重装。

密钥文件 `shuise.jks` **不在仓库里**（`.gitignore` 排除 `*.jks`），只以 base64 形式存在仓库 Secrets 中：

| Secret | 内容 |
|---|---|
| `KEYSTORE_BASE64` | `shuise.jks` 的 base64 |
| `KEYSTORE_PASSWORD` | keystore 口令 |
| `KEY_ALIAS` | 密钥别名 |
| `KEY_PASSWORD` | 密钥口令 |

> 密钥文件丢了就无法给已装用户推送更新（只能让所有人卸载重装）。本地另存至少两处。

## 构建过程（工作流里做的事）

1. 装 JDK 17 + Gradle 8.7 + Python 3.11
2. `python android/sync_assets.py` —— 把仓库根的 `index.html` 等同步进 `android/app/src/main/assets/www/`
3. `python android/make_res_icons.py` —— 由 `icon-512.png` 生成各密度 launcher 图标
4. `gradle assembleRelease` —— 从 Secrets 解码出 jks，签 release 包
5. 重命名为 `shuise-reader-<run_number>.apk` 并上传

`versionCode` 取 `github.run_number`，所以每次构建都自动递增，不会出现"版本号没变装不上"的问题。

## 本地也能编（可选）

```bash
python android/sync_assets.py
python android/make_res_icons.py
cd android && gradle assembleDebug
```

产物在 `android/app/build/outputs/apk/debug/`。本地没有密钥时，`build.gradle.kts` 会自动回退到 debug 签名。
