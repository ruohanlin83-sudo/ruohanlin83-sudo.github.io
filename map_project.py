import re
from pathlib import Path

VP_BUILTIN_CLASSES = {"clip", "has-sidebar", "image-src", "title", "text", "tagline", "actions", "items"}
VP_BUILTIN_TAGS = {"Content", "ClientOnly", "Badge", "VPButton", "VPTeamMembers"}


def escape_raw_html_tags(text: str) -> str:
    """将注释文本中未加反引号的 <tag...> 自动包裹为 `<tag...>`，防止破坏 Markdown/Vue 渲染"""
    return re.sub(r"(?<!`)(</?[a-zA-Z][^>]*>)(?!`)", r"`\1`", text)


def parse_vue_docblock(vue_text: str) -> dict:
    """提取 .vue 文件顶部注释块中的 @字段 并转义内部尖括号"""
    fields = ["作用", "视觉与交互", "记忆与状态", "修改高频点"]
    info = {}
    for f in fields:
        m = re.search(rf"@{f}:\s*(.+)", vue_text)
        raw_val = m.group(1).strip() if m else "（待补充）"
        info[f] = escape_raw_html_tags(raw_val)
    return info


def build_architecture_doc():
    root = Path(__file__).parent
    docs_dir = root / "docs"
    theme_dir = docs_dir / ".vitepress" / "theme"
    comp_dir = theme_dir / "components"
    index_js = theme_dir / "index.js"
    custom_css = theme_dir / "custom.css"

    index_content = index_js.read_text(encoding="utf-8") if index_js.exists() else ""
    css_content = custom_css.read_text(encoding="utf-8") if custom_css.exists() else ""

    # 1. 解析全局插槽挂载关系
    global_slots = {}
    for match in re.finditer(r"['\"]([^'\"]+)['\"]\s*:\s*\(\)\s*=>\s*\[?([^\n\]]+)\]?", index_content):
        slot_name = match.group(1)
        comps = re.findall(r"h\(\s*([A-Z][a-zA-Z0-9_]*)", match.group(2))
        for c in comps:
            global_slots[f"{c}.vue"] = slot_name

    # 2. 解析所有 .vue 组件的详细说明书
    vue_docs = {}
    if comp_dir.exists():
        for vf in sorted(comp_dir.glob("*.vue")):
            vue_docs[vf.name] = parse_vue_docblock(vf.read_text(encoding="utf-8"))

    custom_css_classes = set(re.findall(r"\.([a-z][a-z0-9-]+)\s*\{", css_content)) - VP_BUILTIN_CLASSES
    md_files = sorted(docs_dir.rglob("*.md"))

    lines = [
        "# 🏛️ Narrarch's Sanctuary 站点架构与组件记忆档案馆",
        "",
        "> **使用指南**：本文件由 `map_project.py` 自动扫描生成。上半部分记录每个 `.vue` 零件的功能与交互细节，下半部分以 `.md` 页面为主视角展示各页面装配了哪些零件。",
        "",
        "---",
        "",
        "## 📦 第一部分：Vue 组件功能详情卡 (`docs/.vitepress/theme/components/`)",
        ""
    ]

    for comp_name, meta in vue_docs.items():
        if comp_name in global_slots:
            mount_badge = f"🌐 全局自动插槽 (`{global_slots[comp_name]}`)"
        else:
            stem = Path(comp_name).stem
            used_mds = [f.relative_to(docs_dir).as_posix() for f in md_files if
                        f"<{stem}" in f.read_text(encoding="utf-8")]
            mount_badge = f"🏷️ `.md` 标签调用 (`<{stem} />`) ➔ 用于: {', '.join(f'`{m}`' for m in used_mds) if used_mds else '暂未引用'}"

        lines.extend([
            f"### 🧩 `{comp_name}`",
            f"- **挂载方式**：{mount_badge}",
            f"- **核心作用**：{meta['作用']}",
            f"- **视觉与交互**：{meta['视觉与交互']}",
            f"- **记忆与状态**：{meta['记忆与状态']}",
            f"- **修改高频点**：{meta['修改高频点']}",
            ""
        ])

    lines.extend([
        "---",
        "",
        "## 🌲 第二部分：各页面引用树（以 `.md` 文件为主视角）",
        ""
    ])

    for md in md_files:
        rel_path = md.relative_to(docs_dir).as_posix()
        content = md.read_text(encoding="utf-8")

        layout_match = re.search(r"^layout:\s*(\w+)", content, re.MULTILINE)
        layout_mode = layout_match.group(1) if layout_match else "doc (默认文章三栏)"
        has_exp_header = bool(re.search(r"^(date|category|status):", content, re.MULTILINE))

        # 过滤掉 VitePress 官方内置标签 (<Content /> 等)
        raw_tags = set(re.findall(r"<([A-Z][a-zA-Z0-9_]*)\b", content))
        used_vue_tags = sorted(raw_tags - VP_BUILTIN_TAGS)

        used_classes = sorted([cls for cls in custom_css_classes if re.search(rf"\b{re.escape(cls)}\b", content)])
        used_assets = sorted(set(re.findall(r"['\"\(](/[a-zA-Z0-9_.-]+\.(?:webp|gif|mp4|png|jpg))", content)))

        lines.append(f"### 📝 `{rel_path}`")
        lines.append(f"- **页面骨架**：`{layout_mode}`")
        if has_exp_header:
            lines.append("- **自动触发**：`ExperimentHeader.vue`（读取 YAML 元数据生成顶部档案头）")
        if used_vue_tags:
            lines.append("- **手动嵌入组件**：")
            for tag in used_vue_tags:
                desc = vue_docs.get(f"{tag}.vue", {}).get("作用", "自定义组件")
                lines.append(f"  - `<{tag} />` ➔ `{tag}.vue`（{desc}）")
        if used_classes:
            lines.append(f"- **引用 `custom.css` 类**：{', '.join(f'`.{c}`' for c in used_classes)}")
        if used_assets:
            lines.append(f"- **引用媒体资源**：{', '.join(f'`{a}`' for a in used_assets)}")
        if not (has_exp_header or used_vue_tags or used_classes or used_assets):
            lines.append("- **页面构成**：纯文本 Markdown（仅加载全站公共基座）")
        lines.append("")

    arch_md = root / "ARCHITECTURE.md"
    arch_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"✅ 已生成最新记忆档案馆：{arch_md}")


if __name__ == "__main__":
    build_architecture_doc()