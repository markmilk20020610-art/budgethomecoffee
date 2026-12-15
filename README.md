# Budget Home Coffee — 全自动英文博客（D 盘本地运行）

零成本英文内容站：DeepSeek 写稿 → Python 生成静态站 → GitHub Actions 每天定时发布到 GitHub Pages → IndexNow 推送 → 后续接 AdSense / Monetag。

- **品牌名**：Budget Home Coffee（咖啡预算入门站，定位 "Cafe-quality coffee at home, without the $1,000 price tag."）
- **已上线地址（GitHub Pages，免费）**：https://markmilk20020610-art.github.io/budgethomecoffee/
- **仓库**：https://github.com/markmilk20020610-art/budgethomecoffee （已推送 main，Pages 已开启 workflow 部署）
- **免费域名申请（进行中）**：`budgethomecoffee.is-a.dev` 的记录文件已推到你的 fork 分支 `add-budgethomecoffee`，点此开 PR：https://github.com/is-a-dev/register/compare/main...markmilk20020610-art:register:add-budgethomecoffee?expand=1
- **免费升级域名**：`https://budgethomecoffee.is-a.dev`（is-a.dev 免费子域名，见下文）
- **现金成本**：¥0（GitHub 仓库 + Actions + Pages 全免费；DeepSeek 约 ¥0.02–0.05/篇）
- **运行位置**：全部在 `D:\workbuddy存储\2026-12-15-10-10-13\autoblog\`

## 目录结构

```
autoblog/
├─ config.json            站点配置（品牌、作者、base_url/base_path、AdSense/Monetag、IndexNow key）
├─ keywords.txt           关键词队列（30 个，按内容日历排序；格式：keyword | cluster | intent | title hint）
├─ .env                   DeepSeek API Key（已 gitignore，不会上传）
├─ content/posts/*.json   文章（1 篇示例 + 之后自动生成）
├─ site/static/           样式 style.css、favicon、封面 SVG（covers/）
├─ scripts/
│  ├─ generate.py         DeepSeek 生成文章 + 生成封面 SVG
│  ├─ build.py            零依赖静态站生成器（HTML / sitemap / RSS / robots / 404）
│  ├─ indexnow.py         向 Bing / Yandex 等推送新文章
│  ├─ set_domain.py       切换域名（base_url / base_path / CNAME）
├─ public/                会被复制到站点根目录（CNAME 等）
├─ deploy/is-a.dev.json   申请免费 is-a.dev 子域名的记录文件
├─ .github/workflows/daily.yml   每天 07:00 UTC 自动写稿→构建→部署
├─ run_daily.bat          Windows 本地一键：生成 1 篇 + 构建
├─ preview.bat            本地预览 http://localhost:8080
├─ dist/                  生产构建结果（base_path=/budgethomecoffee）
└─ dist_local/            本地预览构建结果（base_path 为空）
```

## 日常使用（全部在 D 盘）

```bat
cd /d "D:\workbuddy存储\2026-12-15-10-10-13\autoblog"

preview.bat                       :: 本地预览（自动构建 dist_local 并打开浏览器）
run_daily.bat                     :: 生成 1 篇 + 构建 dist

python scripts\generate.py --count 3        :: 一次生成 3 篇
python scripts\generate.py --keyword "cold brew ratio"
python scripts\generate.py --list           :: 查看队列与已写
python scripts\generate.py --dry-run        :: 不调用 API 的管道测试
python scripts\build.py                     :: 生产构建 -> dist/
python scripts\build.py --local             :: 本地构建 -> dist_local/
python scripts\indexnow.py --limit 10       :: 推送新文章到 IndexNow
```

## 第一步：填入 DeepSeek API Key

编辑 `D:\workbuddy存储\2026-12-15-10-10-13\autoblog\.env`：

```
DEEPSEEK_API_KEY=sk-你的key
DEEPSEEK_MODEL=deepseek-chat
```

（也可以直接把 key 发给我，我写进 `.env`，不会提交到 Git。）

## 第二步：发布到 GitHub Pages（免费）

1. 在 GitHub 新建 **public** 仓库：`budgethomecoffee`（不要勾选 README / .gitignore）。
2. 本地推送（已 `git init` 并完成首次提交）：

```bash
cd /d "D:\workbuddy存储\2026-12-15-10-10-13\autoblog"
git remote add origin https://github.com/markmilk20020610-art/budgethomecoffee.git
git push -u origin main
```

3. 仓库 **Settings → Pages → Build and deployment → Source** 选 **GitHub Actions**。
4. 仓库 **Settings → Secrets and variables → Actions → New repository secret**：
   - Name: `DEEPSEEK_API_KEY`
   - Secret: 你的 DeepSeek key
5. 仓库 **Actions → Daily blog publish → Run workflow**：`count` 填 `3` 手动跑一次。
6. 完成后访问：`https://markmilk20020610-art.github.io/budgethomecoffee/`

之后每天北京时间 15:00 自动生成 1 篇并上线。

## 第三步（可选）：免费升级成更像样的域名 budgethomecoffee.is-a.dev

> is-a.dev 是面向开发者的免费子域名（不是买的 .com，但比 `github.io/xxx` 更像独立品牌），通过 GitHub PR 申请。

1. 你的账号已有 `register` 仓库 fork（is-a.dev/register）。
2. 在该 fork 的 `domains/` 目录新建 `budgethomecoffee.json`，内容复制 `deploy/is-a.dev.json`（已写好：CNAME → `markmilk20020610-art.github.io`）。
3. 向 `is-a-dev/register` 提 PR，等维护者合并（通常 1–7 天）。
4. 合并后执行：

```bash
python scripts/set_domain.py --url https://budgethomecoffee.is-a.dev --cname budgethomecoffee.is-a.dev
python scripts/build.py
git add -A && git commit -m "chore: use budgethomecoffee.is-a.dev" && git push
```

5. 仓库 Settings → Pages → Custom domain 填 `budgethomecoffee.is-a.dev` 保存（会读取 public/CNAME）。

以后有收入了再买 `budgethomecoffee.com`（约 $10/年），同样用 `set_domain.py` 一行切换。

## 第四步：接入广告联盟

过审后改 `config.json` 再 `python scripts/build.py` 即可：

- **Google AdSense**：`"adsense_client": "ca-pub-xxxxxxxxxxxxxxxx"`（自动加脚本 + 生成 `ads.txt`）
- **Monetag**：`"monetag_zone": "1234567"`（自动加 SDK）
- 注意：`*.github.io` / `*.is-a.dev` 这类免费子域名申请 AdSense 通过率不如自有 .com；**Monetag 明确不支持免费托管平台**，所以 Monetag 建议等换成自己的 .com 后再接；GitHub Pages 上先冲 AdSense。

## 内容与 SEO

- 文章结构：H1 由站点生成；正文含 H2/H3、表格、列表、5 个 FAQ（自动生成 FAQPage Schema）、Key takeaways、作者框、相关文章、面包屑。
- 每篇自动生成封面 SVG（品牌色 + 标题），无版权风险；可选填 `PEXELS_API_KEY` 用真实图库（当前脚本默认用 SVG）。
- 站内链接：生成时会把同簇已有文章标题传给 DeepSeek，要求用相对链接 `../slug/` 互链。
- IndexNow key 文件已生成在站点根目录（`c0ffee2026budgetbrew4d7a9e1f3b6c.txt`）。
- 合规页已备齐：About / Contact / Privacy Policy / Disclaimer / Terms / Affiliate Disclosure。

## 当前状态（2026-12-15）

- [x] 品牌与站点：Budget Home Coffee，15 篇英文文章覆盖 6 个内容簇（全部 ≥1100 词、5 FAQ、表格、内链、封面）
- [x] 本地 `.env` 已写入 DeepSeek key；QA 检查 `scripts/check_site.py` 通过（0 错误）
- [x] GitHub 仓库 `budgethomecoffee` 已创建并推送，Pages 已上线
- [ ] **在 GitHub 仓库 Settings → Secrets and variables → Actions 添加 `DEEPSEEK_API_KEY`**（不填的话每日定时任务只会跳过生成并重新部署现有内容）
- [ ] 打开 is-a.dev PR 并等合并（链接见上）；合并后执行 `set_domain.py` 切换
- [ ] 用 GSC / Bing Webmaster 验证站点、提交 sitemap（`https://markmilk20020610-art.github.io/budgethomecoffee/sitemap.xml`）
- [ ] 把 `config.json` 的 `contact_email` 改成你常用的邮箱（当前是 GitHub 邮箱）
- [ ] 文章满 20–30 篇后申请 AdSense；同步注册 Payoneer 与 Amazon Associates
- [ ] 每日自动任务：仓库 Actions → Daily blog publish（已配置每天 07:00 UTC / 北京 15:00，可手动 Run workflow）
