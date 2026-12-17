# caors-ci

面向 GitHub 托管运行器的 C++ 工具链。项目自行选择版本、构建预设和测试范围。
引用时将 `<sha>` 替换为经过验收的完整提交 SHA。

```yaml
steps:
  - uses: actions/checkout@v5
  - uses: synchronized/caors-ci/actions/setup-msvc@<sha>
    with:
      version: '14.41'
      install-if-missing: 'true'
  - run: cmake --preset windows-msvc-release
```

| Action | 环境 | 选择方式 |
| --- | --- | --- |
| setup-msvc | windows-2022 | 工具集系列，默认 x64 宿主和目标，arch 可指定 x86 或 arm64，需有对应组件 |
| setup-gcc | ubuntu-24.04 | GCC 版本 |
| setup-llvm | ubuntu-24.04 或 windows-2022 | Linux 使用 clang++，Windows 先调用 setup-msvc 再使用 clang-cl |
| setup-emscripten | ubuntu-24.04 | 必填完整 SDK 版本，默认缓存和安装，cache 可关闭缓存 |

原生工具链接受数字分段前缀 `version` 和下限 `minimum-version`，取符合条件的最高已安装版本。
默认禁止安装。显式设置 `install-if-missing: 'true'` 时，Linux 使用 apt，Windows 可安装的系列和摘要见
[选择器](scripts/toolchain.py)。原生 Action 导出 CC 和 CXX，使用 Ninja 时若预设指定编译器，应显式传入对应 CMake 变量。
Visual Studio 生成器需要另行指定工具集。Web 使用 emcmake 或项目工具链文件，SDK 位于 EMSDK_DIR。

所有 Action 输出 version、path 和 source，分别表示实际版本、C++ 编译器路径和来源。
使用托管环境的 Python 3.11+、CMake 和 Ninja。运行 `python -B -m unittest discover -s tests` 检查选择逻辑。
PR 和手动验收使用五组环境构建并执行 C++20 测试。项目专属兼容性探测和制品验收由调用方负责。
