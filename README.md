# SignTalk — 15-class sign-language recognition

> The Hugging Face Space keeps its original identifier, `SignAR`; this repository and the product page use **SignTalk**.

[![Live demo](https://img.shields.io/badge/🤗%20Space-live%20demo-brightgreen)](https://huggingface.co/spaces/LawrenceBai/signtalk)
[![License: MIT (code)](https://img.shields.io/badge/License-MIT%20(code)-yellow.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)

Upload a short sign-language clip; the model returns five candidate words with confidence scores for each sliding window.

> **Research demo, not a production translator.** The vocabulary is 15 signs. Frame-level validation is not a video-level accuracy claim, and the pipeline has not been evaluated on independent signers. Do not use it for communication, diagnosis, or any decision with real-world consequences.

## 繁體中文摘要

- 公開 Demo：上傳手語短片，取得每個滑動窗口的前五名候選詞、信心度與中文詞彙對照。
- 管線：MediaPipe 裁切並擷取骨架 → MobileNetV3-Large RGB 特徵 → BiGRU → 前五名候選詞。
- 範圍：15 類詞彙的研究展示；準確率仍待獨立評估，不能當成產品或翻譯服務。

## Live demo

**https://huggingface.co/spaces/LawrenceBai/signtalk**

The Gradio Space returns candidate scores, Traditional Chinese glosses, and JSON output. The model loads lazily, so the first request can take a while.

## How it works

```
video
  └─ MediaPipe Holistic: crop the signer, extract pose + hand landmarks
       ├─ landmark stream ─┐
       └─ RGB frames → MobileNetV3-Large features ─┐
                                                    ├─ sliding window → BiGRU → top-5 candidates
```

- **Cropping and landmarks** — MediaPipe Holistic focuses on the upper body and hands, which removes most background noise.
- **RGB features** — MobileNetV3-Large, ImageNet-pretrained, extracts one feature vector per frame.
- **Temporal model** — a two-layer BiGRU with attention pooling scores each sliding window.
- **Output** — five candidate words with confidence, plus a Chinese gloss and a JSON record.

The original Flask application also includes optional LLM sentence assembly and translation (OpenAI). That path is a legacy prototype; the public Gradio demo returns candidate words only.

## Vocabulary (15 classes)

| | | | | |
| --- | --- | --- | --- | --- |
| deaf | eat | fish | friend | happy |
| like | nice | orange | sister | student |
| teacher | want | what | white | yes |

## Evaluation status

- `model_output/classification_report.txt` is a **frame-level** report on the training/validation split. Its 1.0000 scores should not be quoted as video-level accuracy; the split is small and the frames are highly correlated.
- On 2026-12-03, one test clip produced predictions for a single window, and a second clip returned no recognition result. This check verified the inference pipeline only.
- Independent, signer-held-out evaluation is still pending. Until it exists, treat every score as provisional.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r config/requirements.txt
python app.py                    # http://localhost:7860
```

The application reads `model_output/best_model_mps.keras` and `model_output/label_map.json`. Messenger and OpenAI environment variables are optional; without them the web upload path still works.

Docker:

```bash
docker compose up --build        # http://localhost:10000
```

## Repository layout

```text
app.py                     Flask + Socket.IO web application
sliding_window_inference.py sliding-window recognizer
feature_extraction/        RGB (MobileNetV3) and skeleton (MediaPipe) features
model_output/              Keras model, label map, training curves, report
training/                  BiGRU training script
templates/                 upload and queue UI
config/                    requirements
```

## Legacy deployment

The old Zeabur endpoint `https://signar.zeabur.app/` is retired and returns 502. The Facebook Messenger integration is a legacy prototype, not part of the public demo. Use the Hugging Face Space above.

## License

Source code and documentation written by Lawrence Bai are MIT-licensed; see [LICENSE](LICENSE). Datasets, video samples, trained weights, and other research artefacts are **not** MIT-licensed and remain subject to their upstream terms and consent restrictions; see [NOTICE](NOTICE).

## Links

- Live demo: https://huggingface.co/spaces/LawrenceBai/signtalk
- Project page: https://nextbai.github.io/en/projects/signtalk/
- Profile: https://github.com/NextBai