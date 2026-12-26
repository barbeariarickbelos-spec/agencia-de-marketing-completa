"""Minimal inference example for UltraFace RFB-320 INT8 using ONNX Runtime.

Loads the quantized .onnx model, runs it on a single image, prints the
detected faces, and saves an annotated image plus a detections JSON file
next to this script.

Preprocessing is an anisotropic stretch to 320x240 (no letterbox padding)
followed by upstream's fixed ``(x * 255 - 127) / 128`` normalization — no
ImageNet mean/std. The exported graph ends at the raw SSD heads
(``confidences``, ``locations``); softmax, SSD prior decoding and NMS all
happen here, in original-image coordinates after the stretch is undone.
"""

import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont


# ── Configuration ────────────────────────────────────────────────────────────
MODEL_PATH = "ultraface-rfb-320_raspberry_onnx_optimized.onnx"
IMAGE_PATH = "sample_input.jpg"
INPUT_SIZE = (240, 320)  # height, width — the only resolution the RFB-320
# checkpoint and its priors are valid at (see priors below)
CENTER_VARIANCE = 0.1
SIZE_VARIANCE = 0.2
# Upstream WIDER FACE evaluation driver defaults; the published AP numbers
# were measured at these values, which keep the full precision-recall curve.
CONF_THRESHOLD = 0.1
IOU_THRESHOLD = 0.3

# feature_map_w_h_list[320] = ([width_cells_per_level], [height_cells_per_level])
_FEATURE_MAP_WIDTHS = (40, 20, 10, 5)
_FEATURE_MAP_HEIGHTS = (30, 15, 8, 4)
# min_boxes: candidate anchor sizes (pixels, at the 320x240 reference) per level.
_MIN_BOXES = ((10, 16, 24), (32, 48), (64, 96), (128, 192, 256))
_REFERENCE_WIDTH, _REFERENCE_HEIGHT = 320, 240


# ── Priors (SSD anchors) ─────────────────────────────────────────────────────
def generate_priors() -> np.ndarray:
    """Generate the 4420 RFB-320 SSD priors in center form, normalized [0, 1].

    Loop order (outer over feature-map height, inner over width) matches
    upstream exactly — transposing it silently produces plausible-looking
    but wrong boxes.
    """
    priors = []
    for level, (w_cells, h_cells) in enumerate(
        zip(_FEATURE_MAP_WIDTHS, _FEATURE_MAP_HEIGHTS, strict=True)
    ):
        for j in range(h_cells):
            for i in range(w_cells):
                x_center = (i + 0.5) / w_cells
                y_center = (j + 0.5) / h_cells
                for min_box in _MIN_BOXES[level]:
                    w = min_box / _REFERENCE_WIDTH
                    h = min_box / _REFERENCE_HEIGHT
                    priors.append([x_center, y_center, w, h])
    return np.clip(np.array(priors, dtype=np.float32), 0.0, 1.0)


PRIORS = generate_priors()  # [4420, 4], (cx, cy, w, h)


# ── Preprocessing ─────────────────────────────────────────────────────────────
def preprocess(image_path: str) -> tuple[np.ndarray, tuple[int, int]]:
    """Anisotropic stretch to 320x240 then upstream's fixed normalization.

    Returns:
        input_array: [1, 3, 240, 320] float32.
        orig_size: (width, height) of the source image, to undo the stretch.
    """
    image = Image.open(image_path).convert("RGB")
    orig_w, orig_h = image.size
    target_h, target_w = INPUT_SIZE

    resized = image.resize((target_w, target_h), Image.BILINEAR)
    array = np.asarray(resized, dtype=np.float32)  # [H, W, 3], 0-255
    array = (array - 127.0) / 128.0
    array = array.transpose(2, 0, 1)[None, ...]  # -> [1, 3, H, W]
    return np.ascontiguousarray(array), (orig_w, orig_h)


# ── Inference ─────────────────────────────────────────────────────────────────
def load_session(model_path: str) -> ort.InferenceSession:
    """Create an ONNX Runtime session on the CPU execution provider.

    On aarch64 this dispatches quantized convolutions to MLAS/KleidiAI.
    Latency measured on an x86 machine reflects a different kernel set.
    """
    return ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])


def run_inference(
    session: ort.InferenceSession, input_array: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Return the raw ``(confidences [1, 4420, 2], locations [1, 4420, 4])`` heads."""
    confidences, locations = session.run(
        None, {session.get_inputs()[0].name: input_array}
    )
    return confidences[0], locations[0]  # drop the batch dim


# ── Postprocessing ────────────────────────────────────────────────────────────
def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    shifted = x - x.max(axis=axis, keepdims=True)
    exp = np.exp(shifted)
    return exp / exp.sum(axis=axis, keepdims=True)


def decode_locations(locations: np.ndarray, priors: np.ndarray) -> np.ndarray:
    """Decode SSD regression deltas against the priors, in center form."""
    centers = locations[:, :2] * CENTER_VARIANCE * priors[:, 2:] + priors[:, :2]
    sizes = np.exp(locations[:, 2:] * SIZE_VARIANCE) * priors[:, 2:]
    return np.concatenate([centers, sizes], axis=-1)


def center_form_to_corner_form(boxes: np.ndarray) -> np.ndarray:
    return np.concatenate(
        [boxes[:, :2] - boxes[:, 2:] / 2, boxes[:, :2] + boxes[:, 2:] / 2], axis=-1
    )


def nms(boxes: np.ndarray, scores: np.ndarray, iou_threshold: float) -> list[int]:
    """Greedy hard NMS. A single foreground class (face), so no per-class split."""
    x1, y1, x2, y2 = boxes[:, 0], boxes[:, 1], boxes[:, 2], boxes[:, 3]
    areas = (x2 - x1).clip(0) * (y2 - y1).clip(0)
    order = scores.argsort()[::-1]

    keep = []
    while order.size > 0:
        i = order[0]
        keep.append(int(i))
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])
        inter = (xx2 - xx1).clip(0) * (yy2 - yy1).clip(0)
        iou = inter / (areas[i] + areas[order[1:]] - inter + 1e-9)
        order = order[1:][iou <= iou_threshold]
    return keep


def postprocess(
    confidences: np.ndarray, locations: np.ndarray, orig_size: tuple[int, int]
) -> list[dict]:
    """Decode raw SSD heads into face detections in original-image coordinates."""
    scores = softmax(confidences, axis=-1)[:, 1]  # class 1 = face, 0 = background
    boxes_center = decode_locations(locations, PRIORS)
    boxes = center_form_to_corner_form(boxes_center)  # normalized [0, 1] xyxy

    # Priors are non-square-aspect normalized: scale x by width, y by height.
    model_h, model_w = INPUT_SIZE
    boxes = boxes.copy()
    boxes[:, [0, 2]] *= model_w
    boxes[:, [1, 3]] *= model_h

    keep = scores > CONF_THRESHOLD
    boxes, scores = boxes[keep], scores[keep]
    if boxes.shape[0] == 0:
        return []

    keep_idx = nms(boxes, scores, IOU_THRESHOLD)
    boxes, scores = boxes[keep_idx], scores[keep_idx]

    # Undo the anisotropic stretch: divide by the per-axis scale used in
    # preprocess() (320 -> orig_w, 240 -> orig_h independently).
    orig_w, orig_h = orig_size
    boxes[:, [0, 2]] *= orig_w / model_w
    boxes[:, [1, 3]] *= orig_h / model_h
    boxes[:, [0, 2]] = boxes[:, [0, 2]].clip(0, orig_w)
    boxes[:, [1, 3]] = boxes[:, [1, 3]].clip(0, orig_h)

    detections = []
    for box, score in zip(boxes, scores, strict=True):
        detections.append(
            {
                "class_name": "face",
                "score": round(float(score), 4),
                "box": [round(float(v), 1) for v in box],
            }
        )
    return detections


# ── Save Results ──────────────────────────────────────────────────────────────
def save_results(image_path: str, detections: list[dict], output_dir: Path) -> None:
    """Write the annotated image and the detections JSON next to this script."""
    image = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14
        )
    except OSError:
        font = ImageFont.load_default()

    for det in detections:
        x1, y1, x2, y2 = det["box"]
        draw.rectangle([x1, y1, x2, y2], outline="red", width=2)
        draw.text(
            (x1, max(0.0, y1 - 16)),
            f"{det['class_name']} {det['score']:.2f}",
            fill="red",
            font=font,
        )

    image_out = output_dir / "sample_output.jpg"
    image.save(str(image_out))
    print(f"Annotated image saved: {image_out}")

    json_out = output_dir / "detections.json"
    with open(json_out, "w") as handle:
        json.dump(detections, handle, indent=2)
    print(f"Detections JSON saved: {json_out}")


# ── Main ──────────────────────────────────────────────────────────────────────
def main() -> None:
    here = Path(__file__).parent
    model_path = here / MODEL_PATH
    image_path = here / IMAGE_PATH

    print(f"Loading model: {model_path.name}")
    session = load_session(str(model_path))

    print(f"Running inference on: {image_path.name}")
    input_array, orig_size = preprocess(str(image_path))
    confidences, locations = run_inference(session, input_array)

    detections = postprocess(confidences, locations, orig_size)
    print(f"\nDetections ({len(detections)}):")
    for det in detections:
        x1, y1, x2, y2 = det["box"]
        print(
            f"  {det['class_name']:<6} {det['score']:.2f}  box=[{x1:.0f}, {y1:.0f}, {x2:.0f}, {y2:.0f}]"
        )

    save_results(str(image_path), detections, here)


if __name__ == "__main__":
    main()
