# Malimg: malware families as images

A small CNN, trained from scratch, that recognises which of **25 malware families** a Windows binary belongs to, **without running it or disassembling it**: it only looks at its bytes drawn as a grayscale picture.

**Test set: 954 of 957 samples right · macro F1 0.9917 · 22 of 25 families perfect.**

Short write-up on my portfolio: [alfredomunoz.pages.dev/en/projects/malimg](https://alfredomunoz.pages.dev/en/projects/malimg/)

<p align="center">
  <img src="assets/families.png" alt="One sample of each of the 25 Malimg families, as grayscale images" width="100%">
</p>

## The idea

Nataraj et al. (2011) proposed reading an executable byte by byte and painting each byte (0-255) as a gray pixel, cutting the stream into rows whose width depends on the file size. Variants of the same family share most of their code, so they share **textures**: the `.text` section, the packed data, the padding and the headers end up as recognisable bands. A CNN is good at exactly that.

You can try it on any file of your own machine; [`tools/bin2img.py`](tools/bin2img.py) needs nothing but Python:

```console
$ python3 tools/bin2img.py /bin/ls -o ls.png
/bin/ls: 163 KB -> 384x433 -> ls.png
```

<p align="center">
  <img src="assets/ls.png" alt="/bin/ls drawn as a grayscale image" width="260">
</p>

## How I got there

```mermaid
flowchart LR
    A[PE binary] -->|1 byte = 1 pixel| B[grayscale image]
    B -->|resize 256x256| C[3 x Conv2D + MaxPooling]
    C --> D[Dense 256]
    D --> E[softmax · 25 families]
```

The dataset is **heavily imbalanced** (Allaple.A has 36.9 times more images than Skintrim.N), so a model that always answers "Allaple.A" already gets 32 % accuracy while knowing nothing. That is why every experiment is compared on **macro F1**, where every family weighs the same, and why the test set was used **once**, at the very end.

I started from the CNN starter of an earlier assignment and changed **one thing per experiment**, writing down the hypothesis before training and reading the log epoch by epoch afterwards:

<p align="center">
  <img src="assets/journey.svg" alt="Validation macro F1 of the 20 experiments" width="100%">
</p>

What I learned on the way (full table in [EXPERIMENTS.md](EXPERIMENTS.md)):

- **Two simple changes did most of the work.** Rescaling pixels to 0-1 (Exp. 3) stopped the loss from jumping around, and giving `EarlyStopping` more patience (Exp. 7) stopped it from cutting training right before the best epochs.
- **Position matters in a binary.** Replacing `Flatten` with `GlobalAveragePooling2D` (Exp. 13) was the worst result (F1 0.72): averaging each feature map throws away *where* a texture is, and in an executable the header, code and data live in different places.
- **More is not better.** An extra conv block, BatchNormalization, more dropout, bigger images or class weights did not beat the plain model once `EarlyStopping` was keeping the right epoch.
- **Transfer learning almost ties.** A frozen MobileNetV2 trained on ImageNet photos (Exp. 19) reaches 0.955 macro F1 in a quarter of the time. I expected photo features to be useless on bytes; they are not, they just miss the fine detail between close variants.
- **Small differences are noise.** The same model with two other seeds moves between 0.953 and 0.970, so anything under 0.02 between experiments is not a real improvement.

## Final model and results

`Rescaling` → `Conv2D(32)` / `Conv2D(64)` / `Conv2D(128)`, each followed by `MaxPooling2D` → `Flatten` → `Dense(256)` → `Dense(25, softmax)`. RMSprop with learning rate 0.0001, up to 50 epochs with `EarlyStopping` (patience 10, best weights restored), 256×256 input. Trained on a Kaggle T4 GPU in about 12 minutes.

| Model | Accuracy | Macro F1 |
|---|---|---|
| Baseline (always Allaple.A), val | 0.3185 | 0.0193 |
| Dense network, val | 0.9653 | 0.9159 |
| Frozen MobileNetV2, val | 0.9837 | 0.9552 |
| **Own CNN (Exp. 11), val** | **0.9892** | **0.9700** |
| **Own CNN (Exp. 11), test** | **0.9969** | **0.9917** |

<p align="center">
  <img src="assets/confusion.png" alt="Confusion matrix on the test set" width="80%">
</p>

The 3 mistakes are all **Swizzor**: two variants (`gen!E` and `gen!I`) confused with each other, and one `gen!E` taken for `C2LOP.gen!g`. They are near-identical variants of the same code, not an imbalance problem: weighting the small families more (Exp. 15) changed nothing.

## Run it

The notebook was written and run on Kaggle, where the dataset is one click away:

1. Open [the Malimg dataset on Kaggle](https://www.kaggle.com/datasets/manmandes/malimg) and create a notebook with a GPU.
2. Import [`notebook/malimg.ipynb`](notebook/malimg.ipynb) and run all cells. It finds the dataset folder by itself.

Locally: `pip install -r requirements.txt`, download the dataset and point the first cell to it.

This was my individual final project for *Artificial Intelligence* in the Software Engineering (Cybersecurity) degree at U-tad, 2026. [`notebook/malimg.ipynb`](notebook/malimg.ipynb) is an English translation of the text, comments and messages (same code and results; the plots come from the original run, so their titles are in Spanish); [`notebook/malimg-es.ipynb`](notebook/malimg-es.ipynb) is the original, exactly as submitted. Both include a section on how AI tools were used during the work.

## References

- L. Nataraj, S. Karthikeyan, G. Jacob, B. S. Manjunath. *Malware Images: Visualization and Automatic Classification*. VizSec 2011.
- Malimg dataset: [kaggle.com/datasets/manmandes/malimg](https://www.kaggle.com/datasets/manmandes/malimg)

---

Alfredo Muñoz · [portfolio](https://alfredomunoz.pages.dev/en/) · [GitHub](https://github.com/Avocado911)
