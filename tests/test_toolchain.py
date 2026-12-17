# SPDX-License-Identifier: MIT
# Copyright (c) 2026 CAORS contributors

"""在本地验证版本选择和工具链拒绝路径，无需安装编译器。"""

import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import toolchain


class ToolchainTests(unittest.TestCase):
    def test_action_entrypoints(self):
        # 从实际入口加载模块，验证跨仓库调用不依赖调用方的工作目录。
        import subprocess
        import tempfile
        import textwrap
        for kind in ("gcc", "llvm", "msvc"):
            action = ROOT / "actions" / f"setup-{kind}"
            body = (action / "action.yml").read_text(encoding="utf-8").split("run: |", 1)[1]
            with tempfile.TemporaryDirectory() as cwd:
                result = subprocess.run([sys.executable, "-B", "-c", textwrap.dedent(body)],
                                        cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                                        env=dict(os.environ, GITHUB_ACTION_PATH=str(action),
                                                 VERSION="invalid", MINIMUM="", INSTALL="false",
                                                 PYTHONUTF8="1"))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("无效版本", result.stderr)

    def test_invalid_arch(self):
        with patch.dict(os.environ, TARGET_ARCH="x64 & echo bad"):
            with self.assertRaises(ValueError):
                toolchain.msvc("", "", False)

    def test_version_boundaries(self):
        self.assertTrue(toolchain.matches("14.44.35207", "14.44", "14.38"))
        self.assertTrue(toolchain.matches("20.1.8", "", "18"))
        self.assertTrue(toolchain.matches("12.4", "12", "12.4.0"))
        self.assertFalse(toolchain.matches("12.2.0", "12", "12.4"))
        self.assertFalse(toolchain.matches("19.1.6", "19.1.7", "18"))
        self.assertFalse(toolchain.matches("14.41", "14.4", ""))
        for version in ("1 2", "18;exit", "14.", "-1", "1.2.3.4"):
            with self.assertRaises(ValueError):
                toolchain.numbers(version)

    def test_no_implicit_install(self):
        with patch.dict(os.environ, VERSION="18", MINIMUM="", INSTALL="false"), \
                patch.object(toolchain, "find", return_value=None), \
                patch.object(toolchain.subprocess, "run") as run:
            with self.assertRaises(RuntimeError):
                toolchain.setup("llvm")
            run.assert_not_called()

    def test_wrong_compiler_rejected(self):
        with patch.dict(os.environ, VERSION="18", MINIMUM="", INSTALL="true"), \
                patch.object(toolchain, "find", return_value=("19.1.7", "clang", "clang++")):
            with self.assertRaises(RuntimeError):
                toolchain.setup("llvm")


if __name__ == "__main__":
    unittest.main()
