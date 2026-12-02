# Project methodology and milestones

## Foundation

Use one report notebook, small typed Python helpers, a public Git repository,
and reproducible environments. Native Windows supports team development and
photo preparation; the Legion's WSL2 environment provides NVIDIA GPU training.
The repository starts with an unexecuted notebook outline. Record actual
experiments as each task is implemented.

## Task 1 — CIFAR-100 animals and people (20%)

Use the 50 fine-grained classes in the course brief’s appendix (*COMP 4930SEF Project*,
2026), remapping them to integer labels 0–49. Split the 25,000 development images into a fixed stratified 20,000 training
and 5,000 validation set. Reserve the official 5,000 test images for final evaluation.

Compare exactly three architectures:

1. ImageNet-pretrained MobileNet V1 (Howard et al., 2017) with a new classification head.
2. A compact custom CNN trained from scratch.
3. ImageNet-pretrained EfficientNetV2B0 (Tan & Le, 2021) with a new classification head.

Use compact global-average-pooling heads, modest training-only augmentation,
staged fine-tuning, early stopping and best-checkpoint saving. MobileNet expects
pixels scaled to [-1, 1]; EfficientNetV2's built-in preprocessing expects [0, 255].
Keep pretrained BatchNorm statistics stable when fine-tuning and recompile after
changing trainability (Chollet, 2023). Resize per batch to limit host memory. Use GPU mixed
precision with a float32 classifier output after verifying the training device.

Use a bounded development budget, then compare locked configurations across seeds
42, 43 and 44 on the same split. Mean validation accuracy is the primary selection
measure; report macro-F1, per-class errors, confusion matrices, top-5 accuracy,
parameters, runtime and variability. Use the per-class errors to examine performance
across subsets of the data (Huyen, 2022, Chapter 6). Use macro-F1, then fewer parameters to resolve
exact ties. Explain the reasons for adjustments and outcomes using actual evidence.

The final evaluation uses the seed-42 best-validation checkpoint of the selected
configuration, with its preprocessing and label mapping preserved. Keep the test
set out of model selection. Evaluate that locked checkpoint once and retain it
for Task 2. Lectures and labs serve as references; the project brief and the
experimental design determine the workflow.

## Task 2 — team-collected photographs (35%)

The agreed classes are `mug`, `glass_bottle`, `plastic_bottle`, `metal_can`, and
`drink_carton`. Class 3 includes intact aluminium and steel beverage cans.
The three members collected 600 photos of 60 designs across two sessions.
Each class has 12 designs. One design from each photographer per class goes to
validation, giving 450 training and 150 validation photos. The fixed 25-photo
gallery covers all 15 validation designs. See the [collection guide](data-collection.md)
for the labels and the [Legion training guide](task2-training.md) for the commands.
The notebook adapts the actual Task 1 checkpoint, compares head training with
fine-tuning, and reports accuracy, macro-F1 and errors by class and capture condition.

## Task 3 — AG News topic classification (35%)

Use the four AG News benchmark classes: World, Sports, Business, Sci/Tech
(Zhang et al., 2015). The original dataset
has 120,000 training and 7,600 test examples. Use the pinned
`tensorflow-datasets` dependency to load `ag_news_subset:1.0.0`, explicitly
combining title and description (TensorFlow, 2022). Document the source, research-use terms, original
counts and exclusions from duplicate auditing. Preserve the official test set;
exclude development overlap with it and conflicting-label text groups, then take
the first fixed stratified group fold for an approximately 80/20 split.

Use one text CNN based on Kim (2014), with TextVectorization, an embedding,
parallel Conv1D widths of 3/4/5, max pooling over valid token windows, dropout and
a four-class classifier. Start
with a 20,000-token vocabulary, 128-token sequences and 128-dimensional embeddings. Fit vocabulary
on training data only. Document cleaning, unknown words and truncation, compare
64- and 128-token inputs, and analyse actual classification errors. Perform a final
held-out evaluation after configuration selection. Follow the
[Task 3 implementation guide](task3-guide.md) for the preliminary audit,
padding rule, training settings, evaluation and staged PR handoff.

## Reporting and submission (video: 10%)

The notebook includes title/group/member information, introduction, Task 1,
recommendation and final evaluation, Task 2, Task 3, and references. Preserve
execution outputs, figures and required implementation code. Supply full names
and 8-digit IDs when the group confirms them.

Prepare one separate document containing the declaration, workload allocation
and individual summaries, plus a 5–8 minute video with every member presenting.
Submit these three deliverables through OLE; separate photo files are excluded
from the OLE submission. Target 3 December 2026, ahead of the official deadline
of 4 December, 23:59 Hong Kong time. Verify the submission status after uploading.

The course brief assumes equal contributions (*COMP 4930SEF Project*, 2026). Any agreed unequal allocation requires
notification to Kayley by 19 November, 23:59, with all members CC'd and consenting.

## References

Chollet, F. (2023, June 25). *Transfer learning & fine-tuning*. Keras. <https://keras.io/guides/transfer_learning/>

*COMP 4930SEF project* [Course project brief]. (2026).

Howard, A. G., Zhu, M., Chen, B., Kalenichenko, D., Wang, W., Weyand, T., Andreetto, M., & Adam, H. (2017). *MobileNets: Efficient convolutional neural networks for mobile vision applications*. arXiv. <https://doi.org/10.48550/arXiv.1704.04861>

Huyen, C. (2022). *Designing machine learning systems: An iterative process for production-ready applications*. O’Reilly Media. <https://www.oreilly.com/library/view/designing-machine-learning/9781098107956/>

Kim, Y. (2014). Convolutional neural networks for sentence classification. In A. Moschitti, B. Pang, & W. Daelemans (Eds.), *Proceedings of the 2014 Conference on Empirical Methods in Natural Language Processing (EMNLP)* (pp. 1746–1751). Association for Computational Linguistics. <https://doi.org/10.3115/v1/D14-1181>

Tan, M., & Le, Q. (2021). EfficientNetV2: Smaller models and faster training. In M. Meila & T. Zhang (Eds.), *Proceedings of the 38th International Conference on Machine Learning* (Vol. 139, pp. 10096–10106). PMLR. <https://proceedings.mlr.press/v139/tan21a.html>

TensorFlow. (2022, December 6). *ag_news_subset*. TensorFlow Datasets. <https://www.tensorflow.org/datasets/catalog/ag_news_subset>

Zhang, X., Zhao, J., & LeCun, Y. (2015). Character-level convolutional networks for text classification. In C. Cortes, N. D. Lawrence, D. D. Lee, M. Sugiyama, & R. Garnett (Eds.), *Advances in neural information processing systems* (Vol. 28, pp. 649–657). Curran Associates. <https://proceedings.neurips.cc/paper/2015/hash/250cf8b51c773f3f8dc8b4be867a9a02-Abstract.html>
