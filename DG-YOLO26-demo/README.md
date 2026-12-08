# DG-YOLO26 — Visualization Demo

[中文说明](README_zh-CN.md)

A small demonstration of how to visualize DG-YOLO26 detection results for apricot tree diseases and pests.

**The full implementation will be released after the paper is accepted.**

This preview draws three stored DG-YOLO26 predictions on one example image. It runs without a GPU or model weights and does **not** perform model inference. Training code, model architecture, checkpoints, and the full dataset are not included in this preview.

![Example visualization](examples/demo_preview.jpg)

## Quick start

Use Python 3.10 or later. From the demo directory, run:

```bash
python -m pip install -r requirements.txt
python demo.py
```

The output is saved to `outputs/demo_result.png`. The default confidence threshold is `0.25`, which displays all three supplied detections: one mite infestation region and two bacterial shot hole (BSH) targets.

To change the display threshold or output path:

```bash
python demo.py --conf 0.5 --output outputs/high_confidence.png
```

This filters the stored detections; it does not rerun the detector.

## Files

```text
demo.py                     # Standalone visualization script
requirements.txt            # Pillow dependency
README.md                   # English instructions and release status
README_zh-CN.md              # Chinese instructions
examples/apricot.jpg         # One cropped example image
examples/predictions.json    # Three stored DG-YOLO26 predictions
examples/demo_preview.jpg    # Output preview shown above
```

## Use other saved predictions

Supply a matching image and a JSON file with the same structure as the included example:

```bash
python demo.py --image your_image.jpg --predictions your_predictions.json
```

`image_size` is `[width, height]`. Each detection contains `class_id`, `label`, `confidence`, and `bbox_xyxy` in pixel coordinates `[left, top, right, bottom]`. The optional `image_sha256` field checks that the image matches the predictions. If you provide a different image, update or omit this field in your own JSON file.

The supplied sample uses an identical crop of the original image and a translation of the stored box coordinates. Scores and predicted classes are unchanged. The JSON records the original image name, original image hash, crop, and packaged image hash. It contains no ground-truth labels.

## Example image source

The example is a crop of `Apricot_Cloudy day_Mobile camera6_3339.jpg` from [ATZD01](https://github.com/meanlang/ATZD01). The image remains subject to the original dataset's terms. For the dataset description, see Li et al., [*Apnet: Lightweight network for apricot tree disease and pest detection in real-world complex backgrounds*](https://doi.org/10.1186/s13007-025-01324-5), *Plant Methods* (2025).
