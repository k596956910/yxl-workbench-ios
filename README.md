# 银响力工作台 · iPhone 原生 App（可一键安装 + 发版无感）

## 这是什么

一个**原生 iOS 空壳 App**：全屏 WebView 打开咱们现有的工作台网页（`syzkjgs.com`）。
功能全在网页里，所以：

- **像真 App**：从桌面图标打开，全屏，没有 Safari 的地址栏和底部按钮。
- **发版无感**：改功能 = 改网页，App 打开就是新版；不用刷新、不用点更新、不用重装。
- **不花冤枉钱**：不用买 Mac，不用买 688 元开发者账号；用免费 Apple ID + GitHub 免费云编译。
- **签名不用管**：7 天到期由 SideStore 后台自动续，配对文件装好后不用每周连电脑。

## 为什么这么设计

| 问题 | 解法 |
|---|---|
| PWA 到仓库跳局域网被踢回 Safari，冒出浏览器按钮 | 原生壳里跳任何网址都没有工具栏 |
| 真 App 要 Mac 编译 | GitHub 云编译（免费 macOS 机器） |
| 真 App 装真机要钱 | 免费 Apple ID + SideStore 自签 |
| 免费签名 7 天到期 | SideStore 配对文件 + 后台自动续签 |
| App Store 发版要审核 | 内容在网页，改网页即发版，绕过审核 |

## 文件清单

```
ios-shell/
├── Sources/YXLWorkbenchApp.swift   # 壳 App 全部代码（WebView + 自签信任 + 下拉刷新）
├── project.yml                     # XcodeGen 工程描述（编译配置、权限）
├── .github/workflows/build.yml     # 云编译：一键生成 unsigned IPA
├── scripts/
│   ├── install.bat                 # 【双击这个】Windows 一键准备工具
│   └── install.py                  # 下载工具/解压/生成配对文件引导
└── docs/首次安装.md                # 完整图文步骤（从注册 GitHub 到装进手机）
```

## 老板的操作顺序（照着走一遍，以后省心）

1. **注册 GitHub**（2 分钟）→ 把账号给我，我传代码 + 配好云编译
2. **点一下云编译**（我也可以教你点）→ 下载 IPA 放到 `build/`
3. **双击 `scripts\install.bat`** → 自动装好工具
4. **数据线连手机** → 按 `docs/首次安装.md` 装 SideStore + 配对文件 + 工作台 App（一次）
5. 以后：**改功能我改网页，你打开就是新版**；签名自动续，不用管

详细的每一步、截图位置、常见问题 → **`docs/首次安装.md`**

## 技术备注（给我自己/以后维护）

- 首页地址写死在 `Sources/YXLWorkbenchApp.swift` 的 `HOME_URL`。
- 自签证书信任只放行 `syzkjgs.com` 和局域网 IP，其他域名走系统默认（安全）。
- 摄像头权限（京东清点扫码）在 `project.yml` 的 `NSCameraUsageDescription`。
- 壳升级才改 `project.yml` 的 `MARKETING_VERSION` + 重新云编译；日常发版不用动这里。
- 若 SideStore/AltServer 官方下载地址变更，改 `scripts/install.py` 的 `TOOLS` 字典，或按文档手动下载。
