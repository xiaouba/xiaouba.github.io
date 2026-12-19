"""Validate Hugo post front matter and local images, and optionally build the blog."""

import argparse
from datetime import date, datetime, time
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

# Code samples and comments may contain image syntax that is never rendered.
IGNORED_MARKUP = re.compile(
    r"^ {0,3}(?P<fence>`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}(?P=fence)[`~]*[ \t]*$|\Z)"
    r"|<!--.*?-->"
    r"|(?<!`)(?P<ticks>`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)(?P=ticks)(?!`)",
    re.MULTILINE | re.DOTALL,
)
MARKDOWN_IMAGE = re.compile(
    r"(?<!\\)!\[(?:\\.|[^\]\\])*\]\(\s*"
    r"(?:<(?P<angle>[^>\n]+)>|(?P<plain>(?:[^\s()]|\([^\s()]*\))+))"
)
HTML_IMAGE = re.compile(
    r"(?:<img|\{\{[<%]\s*figure)\s[^>]*?\bsrc\s*=\s*[\"'](?P<src>[^\"']+)[\"']",
    re.IGNORECASE,
)


def git_paths(*args):
    result = subprocess.run(
        ["git", *args, "-z", "--", "content/posts/*.md"],
        check=True,
        stdout=subprocess.PIPE,
    )
    return [Path(path) for path in result.stdout.decode("utf-8").split("\0") if path]


def selected_posts(target):
    if target is not None:
        return [target]

    changed = (
        git_paths("diff", "--name-only", "--diff-filter=AMR")
        + git_paths("diff", "--cached", "--name-only", "--diff-filter=AMR")
        + git_paths("ls-files", "--others", "--exclude-standard")
    )
    paths = [path for path in dict.fromkeys(changed) if path.is_file()]
    if not paths:
        paths = [path for path in git_paths("ls-files") if path.is_file()]
    return paths


def load_yaml():
    try:
        import yaml
    except ImportError:
        sys.exit("缺少 PyYAML，请按 README 安装校验依赖。")

    class FrontMatterLoader(yaml.SafeLoader):
        # Hugo uses YAML 1.2 booleans. Avoid interpreting yes/no as bool.
        yaml_implicit_resolvers = {
            key: [rule for rule in rules if rule[0] != "tag:yaml.org,2002:bool"]
            for key, rules in yaml.SafeLoader.yaml_implicit_resolvers.items()
        }

        def construct_mapping(self, node, deep=False):
            keys = set()
            for key_node, _ in node.value:
                key = self.construct_object(key_node, deep=deep)
                if key in keys:
                    raise ValueError(f"重复的 YAML 字段：{key}")
                keys.add(key)
            return super().construct_mapping(node, deep=deep)

    FrontMatterLoader.add_implicit_resolver(
        "tag:yaml.org,2002:bool", re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$"),
        list("tTfF"),
    )
    return yaml, FrontMatterLoader


def parse_date(value):
    if isinstance(value, datetime):
        return value.astimezone()
    if isinstance(value, date):
        return datetime.combine(value, time.min).astimezone()
    if isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone()
    raise ValueError("date 必须是 ISO 日期或时间")


def exact_file(root, relative):
    """Match case exactly, because macOS does not but the Linux build does."""
    current = root
    for part in Path(relative).parts:
        if part == ".." or not current.is_dir():
            return False
        if part not in {entry.name for entry in current.iterdir()}:
            return False
        current /= part
    return current.is_file()


def image_errors(path, body):
    body = IGNORED_MARKUP.sub("", body)
    images = [(match["angle"] or match["plain"], True)
              for match in MARKDOWN_IMAGE.finditer(body)]
    images += [(match["src"], False) for match in HTML_IMAGE.finditer(body)]

    errors = []
    for source, is_markdown in dict.fromkeys(images):
        try:
            url = urlsplit(source)
        except ValueError:
            errors.append(f"图片地址无效：{source}")
            continue
        if url.scheme.lower() in {"http", "https", "data"} or url.netloc:
            continue
        target = unquote(url.path)
        relative = target.lstrip("/")
        # PaperMod resolves Markdown images from the bundle, then from assets/.
        if is_markdown and exact_file(Path("assets"), relative):
            continue
        if target.startswith("/"):
            if not exact_file(Path("static"), relative):
                errors.append(f"图片不存在：{source}（以 / 开头的图片应放在 static/）")
        elif path.name != "index.md":
            errors.append(f"普通文章不能引用同目录图片：{source}（请改用 --bundle 目录）")
        elif not exact_file(path.parent, relative):
            errors.append(f"图片不存在：{source}（请检查文件名和大小写）")
    return errors


def validate(path, *, require_published, yaml, loader):
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        if not lines or lines[0] != "---":
            return ["缺少 YAML front matter"], False
        end = lines.index("---", 1)
        data = yaml.load("\n".join(lines[1:end]), Loader=loader)
        if not isinstance(data, dict):
            return ["front matter 必须是 YAML 映射"], False
    except (OSError, UnicodeError, ValueError, TypeError, yaml.YAMLError) as exc:
        return [f"无法读取 YAML front matter（{exc}）"], False

    errors = []
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        errors.append("title 必须是非空字符串")

    draft = data.get("draft")
    if not isinstance(draft, bool):
        errors.append("draft 必须是 YAML 布尔值 true 或 false")
    elif draft and require_published:
        errors.append("draft=true，不能发布")

    try:
        published_at = parse_date(data.get("date"))
        if draft is not True and published_at > datetime.now().astimezone():
            errors.append(f"date 是未来时间（{data['date']}）")
    except (ValueError, OverflowError, OSError) as exc:
        errors.append(f"date 无法解析（{exc}）")

    if draft is not True:
        errors.extend(image_errors(path, "\n".join(lines[end + 1:])))
    return errors, draft is True


def main():
    parser = argparse.ArgumentParser(description="检查 Hugo 文章 front matter 和配图并构建站点")
    parser.add_argument("--check", action="store_true", help="仅校验，不构建")
    parser.add_argument("--file", type=Path, help="仅检查指定文章，要求 draft: false")
    args = parser.parse_args()
    yaml, loader = load_yaml()

    try:
        paths = selected_posts(args.file)
    except (subprocess.CalledProcessError, OSError) as exc:
        sys.exit(f"无法确定待检查文章（{exc}）")
    if not paths:
        sys.exit("没有找到要检查的文章文件。")

    errors = []
    drafts = 0
    print("==> 检查文章 front matter（title/date/draft）和配图...", flush=True)
    for path in paths:
        problems, is_draft = validate(path, require_published=args.file is not None,
                                      yaml=yaml, loader=loader)
        errors.extend(f"{path}: {problem}" for problem in problems)
        drafts += is_draft
    if errors:
        print("\n检查失败：", *[f"- {error}" for error in errors], sep="\n")
        return 2

    print(f"文章检查通过，共 {len(paths)} 篇（含 {drafts} 篇草稿）。", flush=True)
    if args.check:
        return 0

    print("==> 构建站点...", flush=True)
    try:
        subprocess.run(["hugo", "--gc", "--minify"], check=True)
    except FileNotFoundError:
        sys.exit("缺少 Hugo Extended，请按 README 安装。")
    except subprocess.CalledProcessError as exc:
        return exc.returncode
    print("==> 构建完成。请检查 git status，再暂存、提交并推送此次发布所需文件。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
