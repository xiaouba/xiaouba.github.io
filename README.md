# 小藕霸霸的烂笔头

个人博客使用 Hugo Extended、PaperMod 和 GitHub Pages。站点地址为 [blog.xiaouba.xyz](https://blog.xiaouba.xyz/)。

## 双机协作

macOS 和 Windows WSL Ubuntu 均使用 `~/xiaouba.github.io` 作为唯一可写的博客仓库，通过 GitHub `main` 分支同步。Windows 使用原生浏览器预览。

公开文章、可公开的草稿和压缩配图存入 Git。私人草稿、原始资料和大体积素材保存在 Dropbox。仓库是公开的，即使标记为 `draft: true`，推送后的 Markdown 源码仍可被访问。

## 初始化

在 macOS 或 WSL 中安装 Hugo Extended（CI 固定使用 `0.163.3`）、Python 3.10+ 和 uv，执行：

```bash
git clone --recurse-submodules git@github.com:xiaouba/xiaouba.github.io.git ~/xiaouba.github.io
cd ~/xiaouba.github.io
uv venv
uv pip install -r requirements.txt
```

已有仓库首次同步时，执行 `git pull --rebase` 和 `git submodule update --init --recursive`。发布校验优先使用项目的 `.venv`，也支持已安装 PyYAML 的系统 Python。新建文章无需 PyYAML，没有 Hugo 时也可通过 Python 3 创建。

## 写作与预览

每次开工先同步：

```bash
cd ~/xiaouba.github.io
git status
git pull --rebase
```

使用 Doom Emacs `C-c y b` 输入文章标题，或运行：

```bash
./new.sh 文章名
./new.sh --bundle 配图文章名
hugo server -D
```

在浏览器访问 http://localhost:1313/。普通文章生成在 `content/posts/文章名.md`，配图文章采用 Hugo Page Bundle，正文为 `content/posts/配图文章名/index.md`，图片与正文同目录，使用 `![说明](chart.png)` 引用。新文章默认 `draft: true`。

## 发布

发布前填写 `title`、`date` 和 `draft: false`，日期不得晚于当前时间。推荐 ISO 时间格式，例如 `2026-12-19T16:00:00+08:00`。

```bash
./publish.sh --check --file "content/posts/文章名.md"
./publish.sh --file "content/posts/文章名.md"
git status
git add "content/posts/文章名.md"
git commit -m "publish: 文章标题"
git push origin main
```

Page Bundle 应把整篇文章目录及配图一起暂存。省略 `--file` 时，脚本优先校验改动的文章，工作区没有文章改动时校验全部文章。合法草稿可以通过批量校验，指定正式发布的文章必须为 `draft: false`。校验同时检查非草稿文章引用的本地图片是否存在，文件名大小写须一致；不检查外部图片链接和 `cover.image`。`--check` 仅校验，其他模式还会构建网站。提交与推送均由用户执行。

公开草稿可以保持 `draft: true` 并以 `wip:` 提交；到另一台设备拉取后继续编辑。生产构建自动排除草稿和未来日期文章。

GitHub Actions 在推送 `main` 后校验文章、构建网站，并部署到 `gh-pages`。自定义域名由工作流设置 CNAME，GitHub Pages 使用 HTTPS。查看部署进度：

```bash
gh run list --workflow deploy-to-branch.yml --limit 3
```

## Doom Emacs 速查

| 操作 | 快捷键 |
|---|---|
| 新建并打开文章 | `C-c y b` |
| 保存文章 | `C-x C-s` |
| 打开 vterm | `C-c SPC o t` |
| vterm normal state 收起 | `Esc` 后 `SPC o t` |
| 打开 Magit | `C-c SPC g g`（正文），`Esc` 后 `SPC g g`（vterm） |
| 暂存、提交、推送 | Magit `s`、`c c`、`C-c C-c`、`P p` |

上述键位基于当前 Doom 配置。vterm 收起后，已启动的 Hugo 预览进程仍运行；需要停止时使用 `Ctrl+C`。

## 维护

- `hugo.yaml` 管理网站配置，`archetypes/posts.md` 管理文章模板。
- `themes/PaperMod/` 为子模块，站点定制使用项目根目录的 `layouts/`、`assets/` 或 `static/`。
- `public/`、`resources/_gen/`、`.venv/` 是本地生成目录，已忽略。
- 文章使用 UTF-8 和 LF，保留已发布文章的路径与永久链接。
- 若主题缺失，执行 `git submodule update --init --recursive`；若推送因另一台设备领先而失败，保留本地改动并执行 `git pull --rebase`，解决冲突后再推送。

## 许可证

MIT
