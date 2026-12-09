# 说明：APK 编译工作流

本目录的 `build-apk.yml` **没有随仓库上传**，原因是当前 GitHub token 缺少 `workflow` 权限
（GitHub 不允许 OAuth App 创建或修改 `.github/workflows/` 下的文件）。

## 怎么补上（两步，5 分钟）

### 1. 给 token 加 workflow 权限

```bash
gh auth refresh -h github.com -s workflow
```

浏览器会弹出一次授权页，点同意即可。

### 2. 把 workflow 放进仓库

```bash
mkdir -p .github/workflows
cp 本文件旁边的 build-apk.yml .github/workflows/
git add .github/workflows/build-apk.yml
git commit -m "ci: 添加 APK 云端编译"
git push
```

推送后打开仓库的 **Actions** 标签页，会看到 *Build APK* 正在跑；跑完在
**Artifacts** 里下载 `shuise-apk`（里面是 `app-debug.apk`）。

## 也可以完全不用 workflow

本机装好 JDK 17 + Android SDK 后，在 `android/` 目录执行：

```bash
python ../android/sync_assets.py    # 把 H5 同步进 assets/www
python ../android/make_res_icons.py # 生成 launcher 图标
gradle assembleDebug                # 产物在 app/build/outputs/apk/debug/
```

APK 也可以直接发给同学安装（debug 包未签名，Android 会提示"未知来源"，需手动允许）。
