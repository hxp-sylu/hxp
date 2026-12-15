"""Draw saved detections on a user-supplied image without running inference."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
COLORS = [(49, 180, 255), (0, 206, 131), (255, 177, 32), (223, 91, 205)]


def load_font(size, custom=None):
    if custom:
        return ImageFont.truetype(str(custom), size)
    for name in (
        "DejaVuSans.ttf", "Arial.ttf", "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def read_predictions(path, image_path, size):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("coordinate_format") != "xyxy_pixels":
        raise ValueError("Prediction coordinates must use xyxy_pixels.")
    if data.get("image_size") != list(size):
        raise ValueError("Image dimensions do not match the stored predictions.")
    expected = data.get("image_sha256")
    if expected and hashlib.sha256(image_path.read_bytes()).hexdigest() != expected:
        raise ValueError("This image does not match the prediction file's SHA256.")
    detections = data.get("detections")
    if not isinstance(detections, list):
        raise ValueError("The prediction file must contain a detections list.")
    width, height = size
    for index, item in enumerate(detections):
        box, score = item.get("bbox_xyxy", []), item.get("confidence")
        valid_box = (
            len(box) == 4 and all(isinstance(v, (int, float)) and math.isfinite(v) for v in box)
            and 0 <= box[0] < box[2] <= width and 0 <= box[1] < box[3] <= height
        )
        valid_score = isinstance(score, (int, float)) and math.isfinite(score) and 0 <= score <= 1
        if not valid_box or not valid_score:
            raise ValueError(f"Invalid box or confidence in detection {index}.")
        if not isinstance(item.get("class_id"), int) or item["class_id"] < 0:
            raise ValueError(f"Invalid class_id in detection {index}.")
        if not isinstance(item.get("label"), str) or not item["label"].strip():
            raise ValueError(f"Missing label in detection {index}.")
    return detections


def visualize(image, detections, confidence, font_path=None):
    selected = [item for item in detections if item["confidence"] >= confidence]
    width, height = image.size
    size = max(14, round(min(width, height) * 0.025))
    font = load_font(size, font_path)
    line_width, padding = max(2, round(size / 8)), max(3, round(size / 5))
    header = size * 3
    canvas = Image.new("RGB", (width, height + header), (20, 29, 40))
    canvas.paste(image, (0, header))
    draw = ImageDraw.Draw(canvas)
    draw.text((padding * 2, size), f"DG-YOLO26 | Stored predictions | {len(selected)} detections",
              font=font, fill="white")
    for item in selected:
        x1, y1, x2, y2 = item["bbox_xyxy"]
        y1, y2 = y1 + header, y2 + header
        color = COLORS[item["class_id"] % len(COLORS)]
        draw.rectangle((x1, y1, x2, y2), outline=color, width=line_width)
        label = f'{item["label"]} {item["confidence"]:.2f}'
        left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
        text_width, text_height = right - left + 2 * padding, bottom - top + 2 * padding
        x = max(0, min(round(x1), width - text_width))
        y = max(header, round(y1) - text_height - line_width)
        draw.rectangle((x, y, x + text_width, y + text_height), fill=(20, 29, 40),
                       outline=color, width=max(1, line_width // 2))
        draw.text((x + padding - left, y + padding - top), label, font=font, fill="white")
    return canvas, len(selected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, required=True, help="Input image path.")
    parser.add_argument("--predictions", type=Path, required=True, help="Matching prediction JSON file.")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/demo_result.png")
    parser.add_argument("--conf", type=float, default=0.25, help="Display confidence threshold (0 to 1).")
    parser.add_argument("--font", type=Path, help="Optional TrueType font file.")
    args = parser.parse_args()
    if not math.isfinite(args.conf) or not 0 <= args.conf <= 1:
        parser.error("--conf must be between 0 and 1.")
    if args.output.resolve() in (args.image.resolve(), args.predictions.resolve()):
        parser.error("The output path must differ from the input paths.")
    try:
        with Image.open(args.image) as source:
            image = source.convert("RGB")
        detections = read_predictions(args.predictions, args.image, image.size)
        result, count = visualize(image, detections, args.conf, args.font)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        result.save(args.output)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(f"Saved: {args.output}")
    print(f"Displayed {count}/{len(detections)} stored detections at confidence >= {args.conf:g}.")
    print("Visualization only; no model inference was run.")


if __name__ == "__main__":
    main()
