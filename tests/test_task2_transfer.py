"""Check that Task 2 uses the locked Task 1 weights and preserves their features."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
import tensorflow as tf


class ContainerTransferTests(unittest.TestCase):
    """Exercise the report's functions with a small, saved Task 1-shaped model."""

    scope: ClassVar[dict[str, Any]]

    @classmethod
    def setUpClass(cls) -> None:
        report = Path(__file__).resolve().parents[1] / "project_report.ipynb"
        cells = json.loads(report.read_text(encoding="utf-8"))["cells"]
        code = next(c for c in cells if c["id"] == "task2-transfer-code")
        cls.scope = {}
        exec("".join(code["source"]), cls.scope)

    def test_source_rejects_wrong_experiment_and_replaced_weights(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            experiment = "bcfbdbfa0221d719e350"
            relative = f"artifacts/task1/experiments/{experiment}/efficientnetv2b0/42/best.keras"
            checkpoint = root / relative
            checkpoint.parent.mkdir(parents=True)
            checkpoint.write_bytes(b"saved weights")
            digest = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
            manifest = root / "artifacts/task1/final/selection.json"
            manifest.parent.mkdir()
            lock = {
                "experiment_id": experiment,
                "candidate": "efficientnetv2b0",
                "seed": 42,
                "feature_layer": "representation",
                "checkpoint": relative,
                "checkpoint_sha256": digest,
            }
            manifest.write_text(json.dumps(lock), encoding="utf-8")
            verify = self.scope["verify_container_source"]
            self.assertEqual(verify(root), (checkpoint, digest))
            manifest.write_text(json.dumps({**lock, "seed": 44}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "reported winner"):
                verify(root)
            manifest.write_text(json.dumps(lock), encoding="utf-8")
            checkpoint.write_bytes(b"different weights")
            with self.assertRaisesRegex(ValueError, "checksum"):
                verify(root)

    def test_transfer_preserves_pooled_features_and_batchnorm(self) -> None:
        layers = tf.keras.layers
        inputs = layers.Input((128, 128, 3))
        x = layers.Rescaling(1.0 / 255)(inputs)
        x = layers.Conv2D(4, 1, name="top_conv")(x)
        x = layers.BatchNormalization(name="top_bn")(x)
        backbone = tf.keras.Model(
            inputs, layers.Dropout(0.6)(x), name="efficientnetv2-b0"
        )
        photo = layers.Input((128, 128, 3))
        pooled = layers.GlobalAveragePooling2D(name="representation")(backbone(photo))
        source = tf.keras.Model(
            photo, layers.Dense(50)(pooled), name="efficientnetv2b0"
        )
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "best.keras"
            source.save(path)
            model = self.scope["build_container_model"](path)
            sample = tf.reshape(tf.range(128 * 128 * 3) % 256, (1, 128, 128, 3))
            original = tf.keras.Model(photo, pooled)(sample, training=False)
            transferred = tf.keras.Model(
                model.input, model.get_layer("representation").output
            )
            np.testing.assert_allclose(transferred(sample, training=False), original)
            self.assertEqual(model.output_shape, (None, 5))
            body = model.get_layer("efficientnetv2-b0")
            self.assertFalse(body.trainable_weights)
            baseline = body(sample, training=False)
            np.testing.assert_allclose(body(sample, training=True), baseline)
