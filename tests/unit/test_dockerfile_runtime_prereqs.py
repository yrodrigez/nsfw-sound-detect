from pathlib import Path
from unittest import TestCase


def _dockerfile_text() -> str:
    return (Path(__file__).resolve().parents[2] / "Dockerfile").read_text()


class DockerfileRuntimePrereqsTest(TestCase):
    def test_installs_wget_for_panns_runtime_bootstrap(self):
        dockerfile = _dockerfile_text()

        self.assertIn(
            "wget",
            dockerfile,
            "panns_inference shells out to wget at runtime",
        )

    def test_links_panns_home_path_to_provisioned_labels_csv(self):
        dockerfile = _dockerfile_text()

        self.assertIn(
            "curl -fsSL -o /opt/panns_data/class_labels_indices.csv",
            dockerfile,
            "Dockerfile must provision the labels CSV before linking it for panns_inference",
        )
        self.assertIn(
            "ln -sf /opt/panns_data/class_labels_indices.csv",
            dockerfile,
            "Dockerfile must link the provisioned labels CSV into the panns_inference home path",
        )
        self.assertIn(
            "/home/appuser/panns_data/class_labels_indices.csv",
            dockerfile,
            "panns_inference expects labels at the appuser home path",
        )
