# Experiments

One change per experiment, on top of the previous best. The hypothesis was written **before** training; the result is the validation set (the test set was used once, at the end). Same seed for all of them.

| Exp. | Change | Hypothesis | Val accuracy | Val macro F1 | Kept? |
|---|---|---|---|---|---|
| 0 | Always predict the largest family (Allaple.A) | Accuracy looks decent while the model knows nothing | 0.3185 | 0.0193 | baseline |
| 1 | Dense network: `Dense(256)` + `Dense(25)`, 64×64, no regularisation | Learns a lot, but memorises | 0.9653 | 0.9159 | reference |
| 2 | CNN starter as is: 3 `Conv2D` + `MaxPooling2D`, `Dense(512)`, RMSprop 0.001, 12 epochs, 256×256 | Beats the dense net, but memorises | 0.9610 | 0.8844 | start |
| 3 | `Rescaling(1./255)`: pixels from 0-255 to 0-1 | The loss stops jumping and it beats the dense net | 0.9794 | 0.9412 | yes |
| 4 | Learning rate 0.001 → 0.0001 | Smoother curves, but 12 epochs fall short | 0.9707 | 0.9001 | yes |
| 5 | `EarlyStopping` (patience 5, best weights) and up to 50 epochs | Keeps the best epoch and makes use of the low learning rate | 0.9772 | 0.9236 | yes |
| 6 | Learning rate back to 0.001, with `EarlyStopping` | Stops earlier and beats Exp. 3 by keeping the best epoch | 0.9632 | 0.8890 | no |
| 7 | `EarlyStopping` patience 5 → 10 | Gets close to 50 epochs and beats Exp. 5 | 0.9902 | **0.9738** | yes |
| 8 | 4th block `Conv2D(256)` + `MaxPooling2D` | Memorises later with fewer weights | 0.9697 | 0.9036 | no |
| 9 | `BatchNormalization` after each `Conv2D` | The spikes at epochs 17 and 20 do not go away | 0.9827 | 0.9504 | no |
| 10 | `Dropout(0.5)` between `Flatten` and `Dense(512)` | Train no longer reaches 1.0 and it beats Exp. 7 | 0.9859 | 0.9597 | no |
| 11 | `Dense(512)` → `Dense(256)` | Train reaches 1.0 later and it beats Exp. 7 | 0.9902 | 0.9725 | **yes: final model** (same score, half the weights) |
| 12 | `Dropout(0.7)` before `Dense(256)` | Learns more slowly, but beats Exp. 7 | 0.9892 | 0.9692 | no |
| 13 | `GlobalAveragePooling2D` instead of `Flatten` (128 values reach the dense layer, not 115,200) | No gain: each pixel is a byte and the mean loses precision | 0.8971 | 0.7195 | no |
| 14 | Grayscale in 1 channel instead of RGB with the gray copied 3 times | The result changes | 0.9859 | 0.9619 | no |
| 15 | `class_weight` for the imbalance | Macro F1 goes up, and accuracy too | 0.9902 | 0.9734 | no (within noise) |
| 16 | `ReduceLROnPlateau`: start at 0.001, divide by 10 after 3 epochs without improvement | The spikes stay, softer; beats Exp. 11 | 0.9772 | 0.9390 | no |
| 17 | Keep the aspect ratio (`pad_to_aspect_ratio`: pad with black instead of stretching) | Better: stretching the bytes pulls the image out of its family | 0.9827 | 0.9525 | no |
| 18 | 384×384 instead of 256×256 (batches of 64 to fit in the GPU) | Higher macro F1, but memorises earlier | 0.9848 | 0.9561 | no |
| 19 | Transfer learning: frozen MobileNetV2 (ImageNet) + small head | Useless: trained on animals and objects, not bytes | 0.9837 | 0.9552 | comparison |

## Is the improvement real?

Exp. 11 retrained with seeds 42, 1 and 2 (final run): macro F1 0.9700 / 0.9527 / 0.9611. Differences under ~0.02 between experiments are within that range, so only the big jumps (Exp. 3, Exp. 7 and the drop in Exp. 13) are real effects.

GPU training is not bit-for-bit reproducible even with a fixed seed, so the numbers of Exp. 2-18 come from the run in which each one was made, and the rest from the final run of the notebook.

## Test, once

Exp. 11 on the test set: accuracy **0.9969**, macro F1 **0.9917**, 3 mistakes out of 957 (all Swizzor variants).
