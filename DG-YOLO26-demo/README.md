# DG-YOLO26 visualization demo

Draw bounding boxes, class labels and confidence scores on your own image using saved predictions. The script runs on a CPU with Pillow. It does not run the detector. No sample images, predictions or model weights are bundled with this demo.

We plan to release the full training and inference code after the paper is accepted.

## Run the demo

Use Python 3.10 or later. From the `DG-YOLO26-demo` directory, install Pillow and provide your image and its matching JSON file.

```bash
python -m pip install -r requirements.txt
python demo.py --image your_image.jpg --predictions your_predictions.json
```

The default output is `outputs/demo_result.png`. The display threshold is 0.25. To show only boxes with confidence scores of at least 0.5, run the following command.

```bash
python demo.py --image your_image.jpg --predictions your_predictions.json --conf 0.5 --output outputs/filtered.png
```

Use `python demo.py --help` for all options.

## Prediction format

The example below illustrates the JSON format with made-up values. Replace them with your image dimensions and detections.

```json
{
  "image_size": [1280, 960],
  "coordinate_format": "xyxy_pixels",
  "detections": [
    {
      "class_id": 1,
      "label": "BSH",
      "confidence": 0.82,
      "bbox_xyxy": [80, 60, 185, 175]
    }
  ]
}
```

- `image_size` gives the width and height in pixels.
- `bbox_xyxy` gives the left, top, right and bottom edges in pixels, measured from the top left of the image.
- Use a nonnegative integer for `class_id`, a nonempty string for `label` and a score between 0 and 1 for `confidence`.
- An optional top-level `image_sha256` field can hold the lowercase SHA-256 digest of your image file.

## 中文说明

请提供自己的图片和对应的预测 JSON 文件。脚本在图片上绘制检测框、类别和置信度，不运行模型推理。默认显示置信度不低于 0.25 的检测框。上面的 JSON 仅演示文件格式，其中的数值为虚构示例。完整训练和推理代码计划在论文录用后公开。
