# CLAUDE.md

项目是中文个人博客，使用 Hugo Extended 和 PaperMod，通过 GitHub Actions 部署到 https://blog.xiaouba.xyz/。

请先阅读 `README.md`（项目结构、双机写作、发布、部署），并遵循 `AGENTS.md` 中的仓库约定。macOS 与 WSL 使用同一个仓库路径 `~/xiaouba.github.io`。

- 新文章使用 `./new.sh 文章名` 或 `./new.sh --bundle 文章名`，保留 stdout 仅返回绝对路径的 Emacs 调用契约。
- 发布前校验使用 `./publish.sh --check --file "content/posts/文章名.md"`，批量校验使用 `./publish.sh --check`，完整构建使用 `./publish.sh`。
- 依赖 `requirements.txt`，优先使用项目 `.venv`。合法草稿可通过批量校验，指定发布的文章必须是 `draft: false`。
- GitHub 仓库公开，敏感草稿及原始素材存放 Dropbox。公开文章必须保留原有永久链接。
- Git 提交和推送需要显式执行，脚本仅校验与构建。
