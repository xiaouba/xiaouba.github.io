# Repository Guidelines

## Project Structure

This is a Chinese Hugo blog at `~/xiaouba.github.io` on macOS and WSL. Read `README.md` for setup, writing, preview, and publishing. Posts live under `content/posts/`, including Hugo Page Bundles. The About page is `content/about/index.md`, settings are in `hugo.yaml`, and the post template is `archetypes/posts.md`. `themes/PaperMod/` is a Git submodule. Prefer project-level theme overrides. `public/` and `resources/_gen/` are generated output.

## Development and Validation

- `./new.sh 文章名` creates a draft. `./new.sh --bundle 文章名` creates a page bundle. Standard output contains the absolute path for Doom Emacs integration.
- `hugo server -D` previews drafts and published content at `http://localhost:1313`.
- `./publish.sh --check --file "content/posts/文章名.md"` validates a specific post for release.
- `./publish.sh --check` validates changed posts or all posts when none changed, including valid drafts.
- `./publish.sh --file "content/posts/文章名.md"` validates and runs a production build. `hugo --gc --minify` builds the site.
- Install Python validation dependencies from `requirements.txt` in `.venv` using uv. Match the CI Hugo Extended version in `.github/workflows/deploy-to-branch.yml`.

## Writing and Publishing

Write content and UI in Chinese. Use UTF-8 and LF, YAML front matter, concise lowercase keys and descriptive filenames. Published posts require a nonempty title, valid date, and `draft: false`. Preserve existing URLs and use aliases if a published path must change. The public Git repository can contain public drafts and compressed article assets. Keep sensitive drafts and original assets in Dropbox.

Run relevant validation and a production build before release. Review Git status and the staged diff. Scripts do not commit or push. Commit messages should be focused, with `publish:` used for content releases where appropriate. Push to `main` triggers the GitHub Pages workflow. Review deployment configuration when modifying the workflow.
