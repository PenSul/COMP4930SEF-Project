"""Check that container views stay with their designs and their prediction labels."""

import json
import unittest
from pathlib import Path
from typing import Any, ClassVar

import pandas as pd


class ContainerDataTests(unittest.TestCase):
    """Check the report's split and image pipeline using the team's photos."""

    scope: ClassVar[dict[str, Any]]
    photos: ClassVar[pd.DataFrame]

    @classmethod
    def setUpClass(cls) -> None:
        root = Path(__file__).resolve().parents[1]
        cells = json.loads((root / "project_report.ipynb").read_text(encoding="utf-8"))[
            "cells"
        ]
        cls.scope = {}
        for cell in cells:
            if cell["id"] in {"task2-photo-split", "task2-photo-input"}:
                exec(compile("".join(cell["source"]), cell["id"], "exec"), cls.scope)
        data = root / "data/task2"
        if any((data / "manifests").glob("*.csv")):
            cls.photos, _ = cls.scope["load_container_photos"](root)
            return

        # A fresh clone has the labelled JPEGs. The original photo logs stay local.
        classes = json.loads((data / "classes.json").read_text(encoding="utf-8"))
        rows = []
        for photo in sorted((data / "images").glob("*/*/*.jpg")):
            collector, class_name, _ = photo.relative_to(data / "images").parts
            design, view = photo.stem.rsplit("_session_", 1)
            session, _ = view.rsplit("_", 1)
            rows.append(
                {
                    "relative_path": photo.relative_to(root).as_posix(),
                    "class_name": class_name,
                    "collector_id": collector,
                    "object_group_id": design,
                    "session_id": f"session_{session}",
                    "label": classes.index(class_name),
                }
            )
        cls.photos = pd.DataFrame(rows)

    def test_group_split_and_gallery_survive_manifest_reordering(self) -> None:
        split = self.scope["prepare_container_split"]
        rows = split(self.photos)
        pd.testing.assert_frame_equal(
            rows, split(self.photos.sample(frac=1, random_state=7))
        )
        self.assertEqual(rows.groupby("object_group_id")["split"].nunique().max(), 1)
        validation = rows[rows["split"] == "validation"]
        self.assertEqual(len(rows), 600)
        self.assertEqual(len(validation), 150)
        for _, group in validation.groupby("class_name"):
            self.assertEqual(len(group), 30)
            self.assertEqual(set(group["collector_id"]), {"M1", "M2", "M3"})
            gallery = group[group["gallery"]]
            self.assertEqual(len(gallery), 5)
            self.assertEqual(gallery["object_group_id"].nunique(), 3)
            self.assertEqual(gallery["session_id"].nunique(), 2)
            self.assertFalse(
                gallery.duplicated(["object_group_id", "session_id"]).any()
            )
        self.assertEqual(
            rows.loc[rows["gallery"], "split"].unique().tolist(), ["validation"]
        )

    def test_validation_preserves_label_order_and_rgb_scale(self) -> None:
        rows = self.photos.drop_duplicates("class_name").iloc[::-1]
        dataset = self.scope["make_container_dataset"](
            rows, training=False, batch_size=5
        )
        images, labels = next(iter(dataset))
        self.assertEqual(labels.numpy().tolist(), rows["label"].tolist())
        self.assertEqual(tuple(images.shape), (5, 128, 128, 3))
        self.assertEqual(images.dtype.name, "float32")
        self.assertGreater(float(images.numpy().max()), 100.0)
        # Bilinear antialiasing can round a white pixel slightly above 255.
        self.assertLessEqual(float(images.numpy().max()), 255.001)
