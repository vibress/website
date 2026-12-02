"""Exercise the actual read-only admission script with isolated synthetic inputs."""
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
REV = "a" * 40


class PublishGateTests(unittest.TestCase):
    def setUp(self):
        self.env = {
            "PATH": "/usr/bin:/bin",
            "GITHUB_REPOSITORY": "vibress/website",
            "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_REF_PROTECTED": "true",
            "ENABLED": "true",
            "EXPECTED_SHA": REV,
            "APPROVED_SHA": REV,
            "GITHUB_SHA": REV,
        }

    def run_gate(self, env):
        return subprocess.run(
            ["bash", str(ROOT / "tests/check_publish_admission.sh")],
            env=env, capture_output=True, text=True, timeout=5,
        ).returncode

    def test_matching_explicit_pins(self):
        self.assertEqual(self.run_gate(self.env), 0)

    def test_every_missing_input_fails_closed(self):
        for key in self.env:
            if key == "PATH":
                continue
            with self.subTest(key=key):
                env = dict(self.env)
                del env[key]
                self.assertNotEqual(self.run_gate(env), 0)

    def test_wrong_context_and_mismatched_pins(self):
        cases = {
            "GITHUB_REPOSITORY": "other/website",
            "GITHUB_EVENT_NAME": "pull_request",
            "GITHUB_REF": "refs/heads/feature",
            "GITHUB_REF_PROTECTED": "false",
            "ENABLED": "false",
            "EXPECTED_SHA": "b" * 40,
            "APPROVED_SHA": "b" * 40,
            "GITHUB_SHA": "b" * 40,
        }
        for key, value in cases.items():
            with self.subTest(key=key):
                self.assertNotEqual(self.run_gate(dict(self.env, **{key: value})), 0)

    def test_matching_invalid_revisions_still_fail(self):
        for value in ("HEAD", "a" * 39, "A" * 40, "a" * 40 + "\n", "$(false)"):
            with self.subTest(value=value):
                self.assertNotEqual(self.run_gate(dict(self.env, EXPECTED_SHA=value,
                    APPROVED_SHA=value, GITHUB_SHA=value)), 0)


if __name__ == "__main__":
    unittest.main()
