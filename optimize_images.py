"""
双通道静态图像预处理流水线 (optimize_images.py)
目录约定：
  - raw_images/normal/ : 普通照片、壁纸（仅转码压缩为 WebP）
  - raw_images/cutout/ : 白底立绘、贴纸（自动向量化去白底 + 转码为透明 WebP）
  - docs/public/       : 最终输出目录（供 VitePress 站点直接引用）
"""

from pathlib import Path
import numpy as np
from PIL import Image


def remove_white_background(img: Image.Image, threshold: int = 240) -> Image.Image:
    """使用 NumPy 向量化掩码去除纯白/近白背景，保留透明 Alpha 通道。"""
    rgba_img = img.convert("RGBA")
    data = np.array(rgba_img, dtype=np.uint8)

    r, g, b = data[:, :, 0], data[:, :, 1], data[:, :, 2]
    # 找出 RGB 三通道均高于阈值的像素点（近白色背景）
    white_mask = (r >= threshold) & (g >= threshold) & (b >= threshold)

    # 将背景像素的 Alpha 通道置为 0（完全透明）
    data[white_mask, 3] = 0
    return Image.fromarray(data)


def process_image_pipeline(
    src_root: Path,
    dst_dir: Path,
    quality: int = 85,
    max_width: int = 2560,
    white_threshold: int = 240
) -> None:
    normal_dir = src_root / "normal"
    cutout_dir = src_root / "cutout"

    # 自动初始化所需文件夹
    normal_dir.mkdir(parents=True, exist_ok=True)
    cutout_dir.mkdir(parents=True, exist_ok=True)
    dst_dir.mkdir(parents=True, exist_ok=True)

    supported_exts = {".png", ".jpg", ".jpeg", ".webp"}

    # 汇总待处理任务：(文件路径, 是否需要抠图去底)
    tasks = [(p, False) for p in normal_dir.iterdir() if p.suffix.lower() in supported_exts] + \
            [(p, True) for p in cutout_dir.iterdir() if p.suffix.lower() in supported_exts]

    if not tasks:
        print("ℹ️ raw_images/normal 与 raw_images/cutout 均为空，无需处理。")
        return

    for img_path, need_cutout in tasks:
        webp_path = dst_dir / f"{img_path.stem}.webp"

        # 增量判断：目标文件已存在且源图未更新，直接跳过
        if webp_path.exists() and img_path.stat().st_mtime <= webp_path.stat().st_mtime:
            print(f"⏭️ 跳过已处理: {img_path.name}")
            continue

        orig_kb = img_path.stat().st_size / 1024

        with Image.open(img_path) as img:
            # 1. 抠图去白底或色彩模式对齐
            if need_cutout:
                processed = remove_white_background(img, threshold=white_threshold)
            else:
                if img.mode not in ("RGB", "RGBA"):
                    processed = img.convert("RGBA" if "A" in img.getbands() else "RGB")
                else:
                    processed = img.copy()

            # 2. 等比缩放超宽大图
            if processed.width > max_width:
                ratio = max_width / processed.width
                new_size = (max_width, int(processed.height * ratio))
                processed = processed.resize(new_size, Image.Resampling.LANCZOS)

            # 3. 编码输出 WebP（自动保留 RGBA 透明通道）
            processed.save(webp_path, format="WEBP", quality=quality, method=6)

        new_kb = webp_path.stat().st_size / 1024
        tag = "[抠图+压缩]" if need_cutout else "[标准压缩]"
        print(f"✅ {tag} {img_path.name} -> {webp_path.name} ({orig_kb:.1f} KB -> {new_kb:.1f} KB)")


if __name__ == "__main__":
    project_root = Path(__file__).parent
    process_image_pipeline(
        src_root=project_root / "raw_images",
        dst_dir=project_root / "docs" / "public",
        quality=85,
        max_width=2560,
        white_threshold=240
    )