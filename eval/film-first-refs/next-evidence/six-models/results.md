# Baseline35 · Six local model trials

21 December 2026 · M1 Max, 32 GB · Development only

**Keep the existing pipeline.** None of the four ball detectors or their combinations improved a first-control decision. The two jersey models offered no useful improvement on readable #42 examples. No production settings or player credits changed. The current evidence still supports 8.75/10 on the four-game stats rubric.

## Ball location

Each challenger ran on the same 1,444 scheduled crops from 29 November and 6 December. The timing includes setup, decoding and inference. Only the 400 distinct marked frames are scored for location. A hit requires the strongest ball detection at confidence ≥0.30 within 12 pixels of the reviewed centre. A wrong centre is distinct from no proposal. All results are from local CPU runs. Several processes overlapped, and the cached comparison rows have no fresh timing.

| Model | Hits | Wrong | Missing | Wall seconds |
|---|---:|---:|---:|---:|
| Existing path with temporal selection | 348 | 2 | 50 | — |
| Existing wide RF-DETR, frame-local | 314 | 12 | 74 | — |
| [RF-DETR Nano](https://huggingface.co/koppolusameer/rfdetr-basketball-player-ball-referee-detection) | 246 | 63 | 91 | 107.51 |
| [DAMO-YOLO-M](https://huggingface.co/ortizeg/basketball-damo-yolo-m-640) | 172 | 3 | 225 | 341.62 |
| [RTMDet-M](https://huggingface.co/ortizeg/basketball-rtmdet-m-640) | 160 | 3 | 237 | 471.11 |
| [YOLOX-M](https://huggingface.co/ortizeg/basketball-yolox-m-640) | 65 | 0 | 335 | 427.30 |

At 0.10 confidence, hits/wrong rose to 260/130 for Nano, 221/22 for DAMO, 254/27 for RTMDet and 84/2 for YOLOX. Model scores are not calibrated against one another. We applied the published preprocessing and class mappings, including the extra class preceding ball for RTMDet and DAMO. Nano used its 384-pixel processor. The others used their 640-pixel ONNX exports. See the [original benchmark registry and configurations](https://github.com/ortizeg/object-detection-eval).

Testing the guard that accepts only directly measured points supported by neighbouring observations gave one extra hit for Nano at 0.10. Requiring independent model families to agree within eight pixels on a missing ball gave **351 hits, three wrong and 46 missing**. Adding the temporal guard returned to 348/2/50. No option changed any of 227 fixed proposal decisions. The added measurements covered the first 21 frames of the 54 sparse candidates and the scored addresses. These tests cannot measure the recall of new plays outside the schedules.

## Jersey numbers

The 576 Ruzzty addresses come from the earlier shuffled review of 1080p Spars and Dolphins footage. Light-cloth #42 is the target. Unknown patches stay separate. Kit-gated calls use the prior reader at 0.95. The additional location check requires a score of 0.30 and a centre within 13% of the crop width of the prior candidate centre.

| Test | Spars | Dolphins |
|---|---:|---:|
| Readable #42 / readable other / unknown | 42 / 161 / 85 | 20 / 185 / 83 |
| JerseyNet found a location near a readable #42 | 28/42 | 8/20 |
| Existing reader, correct / false / unknown calls | 25 / 0 / 2 | 13 / 12 / 4 |
| Add JerseyNet, correct / false / unknown calls | 24 / 0 / 0 | 7 / 6 / 0 |
| Temporal reader, correct #42 | 0/42 | 0/20 |

[JerseyNet](https://huggingface.co/MHkhan50/jerseynet-onnx) locates numbers and was trained on hockey. It cannot read digits. The filter reduced false calls at a cost of seven correct ones across both games.

[Temporal jersey recognition](https://huggingface.co/prxkc/jersey-number-recognition) had no #42 prediction with any tested decoding variant. The linked architecture repository returned 404. The card describes a 512-dimensional final representation but the actual heads accept 256. All checkpoint tensors loaded strictly into the reconstructed EfficientNet-B0 and two-layer bidirectional LSTM. We tried final hidden states, mean and last output with linear or ReLU projection, eight consecutive aligned frames, repeated central frames and available JerseyNet recrops. The author's separate single-frame checkpoint also never predicted #42 on the frozen tiles. These are transfer tests of reconstructed inference, not a reproduction of the author's evaluation.

Across 158 November and 144 December automatically linked Maccabi torso crops no tested temporal variant returned #35. Number visibility and identity are not independently labelled on those 302 examples, so a #35 recall rate is unknown. Clean rendered #35 and #42 controls also failed. The published class table includes neither target number.

## Verification and limits

The saved protected replay was byte-identical to the previous result, with 9/9 and 15/15 reviewed shot outcomes and classes. The prior 34/39 reviewed recipient matches, 14/78 hold overlaps and 0/5 loose alerts were unchanged. This remains a small, development-influenced sample. No new full-game runtime, independent accuracy or commercial clearance is claimed. The sealed game was untouched.

The two jersey model cards identify MIT and the other four Apache-2.0. All six downloads were pinned and verified against their Hugging Face metadata. Individual training data and distribution rights were not independently cleared. Model downloads and isolated dependencies used the network. Video and inference stayed local.

From Baseline35-dev, recheck saved evidence with these commands.

```bash
d=eval/film-first-refs/next-evidence/six-models
.venv/bin/python -I -B "$d/verify.py"
.venv/bin/python -I -B "$d/filters.py"
.venv/bin/python -I -B eval/film-first-refs/floor-run/events233.py
```

The most useful next test is a game-separated number reader that explicitly trains on #42 versus #15 and #35 with the opposing kit excluded. Measure false names and missed names separately. Preserve unknown when the number or team is obscured.
