# tongji-thesis-checker

[中文](#中文) | [English](#english)

## 中文

`tongji-thesis-checker` 是一个本地运行的同济大学研究生学位论文格式辅助检查工具。它面向 `.docx` / `.doc` Word 文档，默认依据《同济大学研究生学位论文写作指南（2024年5月）》整理检查规则，生成 Markdown 和 HTML 检查报告。

> 本工具为辅助检查工具，不替代学校、学院或导师的最终审核。

### 下载使用

普通用户建议从 GitHub Releases 下载 Windows 免安装版：

1. 下载 `tongji-thesis-checker-windows-x64.zip`
2. 解压压缩包
3. 双击 `tongji-thesis-checker.exe`
4. 选择或拖入 `.docx` / `.doc` 论文文件
5. 检查完成后打开 HTML 报告

第一版优先支持 Windows x64。`.doc` 文件会先临时转换为 `.docx`，优先使用 LibreOffice；Windows 上也可使用 Microsoft Word COM。

### 命令行使用

```bash
python -m pip install -e .
tongji-thesis-checker check --input ./paper.docx
tongji-thesis-checker check --input ./paper.doc
```

指定规则和报告路径：

```bash
tongji-thesis-checker check \
  --input ./paper.docx \
  --standard ./tongji_thesis_checker/standards/tongji_2024.yaml \
  --output-md ./report.md \
  --output-html ./report.html
```

单独转换 `.doc`：

```bash
tongji-thesis-checker convert --input ./paper.doc --output ./paper.docx
```

### 图形化界面

开发环境可直接运行 GUI：

```bash
python -m pip install -e ".[gui]"
tongji-thesis-checker-gui
```

GUI 是核心检查引擎的调用封装，不包含具体检查规则。核心检查能力保持独立，可继续通过 CLI、GUI 或其他前端调用。

GUI 支持：

- 选择 `.docx` / `.doc` 文件
- 拖拽文件到窗口（完整 PySide6 GUI 可用；Tkinter fallback 提供基础选择文件能力）
- 默认使用 `tongji_2024.yaml`
- 显示检查进度和当前阶段
- 显示 ERROR、WARNING、INFO 数量
- 一键打开 HTML 报告
- 一键打开报告输出目录
- 检查失败时显示普通用户可读的错误信息

### 当前检查范围

- 论文必要组成部分和主要标题顺序
- 摘要、Abstract、目录、参考文献等主标题重复
- 中文摘要建议字数、中文/英文关键词数量
- 章、节标题编号连续性、重复编号、末尾点号
- 目录条目与正文标题编号和文字一致性
- 图题、表题、公式编号的重复、跳号和正文引用缺失
- 参考文献列表编号与正文 `[1]` 引用一致性
- 附录 A/B/C 编号和“附录A.1”疑似写法
- A4、页边距、页眉页脚距离等可从 section 读取的页面设置

### 需人工复核或暂不支持

- Word 最终分页、页码、自动目录域的真实渲染结果
- 页眉文字是否逐页对应当前章节
- 公式编号是否视觉右对齐
- 图片清晰度、跨页表续表提示
- 复杂样式继承下的最终字体、字号、行距和缩进
- 学术内容正确性、表达质量和原创性判断

### Windows Release 构建

```powershell
.\scripts\build_windows_gui.ps1
```

首次构建并安装依赖：

```powershell
.\scripts\build_windows_gui.ps1 -InstallDependencies
```

本地构建结果：

- 可双击运行目录：`dist\tongji-thesis-checker\`
- Windows 免安装压缩包会生成在 `release\` 目录，文件名为 `tongji-thesis-checker-windows-x64.zip`

项目已配置 GitHub Actions。推送 `v*` 标签时会自动构建 Windows 压缩包，并发布到 GitHub Releases。

注意：`build\tongji-thesis-checker\` 是 PyInstaller 中间目录，不能从这里启动。

如果打包环境中的 PySide6/Qt 无法导入，脚本会自动构建 Tkinter 基础兼容界面版本。该版本仍可选择文件、运行检查、打开报告；完整拖拽体验需要修复 PySide6 后重新打包。

### 项目结构

```text
tongji_thesis_checker/
  cli.py              # 命令行入口
  gui.py              # 桌面 GUI
  checker.py          # 核心检查编排
  document/           # Word 读取和文档模型
  rules/              # 检查规则
  standards/          # 规则配置
  report/             # Markdown / HTML 报告
  utils/              # 编号、单位、.doc 转换辅助
tests/
scripts/
release/
```

### 隐私与安全

- 默认完全本地运行
- 不上传论文文件
- 不收集论文内容
- 不调用外部 API
- 不保留输入文件副本，除非用户显式指定转换或输出路径

## English

`tongji-thesis-checker` is a local thesis-format assistant for Tongji University graduate theses. It checks `.docx` / `.doc` Word documents against rules derived from the May 2024 Tongji graduate thesis writing guide and generates Markdown plus HTML reports.

> This tool is an auxiliary checker. It does not replace final review by the university, school, supervisor, or committee.

### Download

For non-technical users, download the portable Windows package from GitHub Releases:

1. Download `tongji-thesis-checker-windows-x64.zip`
2. Extract the archive
3. Double-click `tongji-thesis-checker.exe`
4. Select or drop a `.docx` / `.doc` thesis file
5. Open the generated HTML report after the check finishes

The first release targets Windows x64. Legacy `.doc` files are converted to `.docx` temporarily with LibreOffice first, or Microsoft Word COM on Windows when available.

### CLI

```bash
python -m pip install -e .
tongji-thesis-checker check --input ./paper.docx
tongji-thesis-checker check --input ./paper.doc
```

Custom rule and report paths:

```bash
tongji-thesis-checker check \
  --input ./paper.docx \
  --standard ./tongji_thesis_checker/standards/tongji_2024.yaml \
  --output-md ./report.md \
  --output-html ./report.html
```

Convert a `.doc` file:

```bash
tongji-thesis-checker convert --input ./paper.doc --output ./paper.docx
```

### Desktop GUI

Run the GUI in a development environment:

```bash
python -m pip install -e ".[gui]"
tongji-thesis-checker-gui
```

The GUI is a thin wrapper around the independent core checking engine. The checking logic remains reusable from CLI, GUI, or future frontends.

The GUI supports file selection, `.docx` / `.doc` input, progress display, issue counts, opening the HTML report, opening the output directory, and user-friendly error messages.

### Scope

- Required thesis sections and major section order
- Duplicate main titles such as abstract, table of contents, references, and acknowledgements
- Chinese abstract length guidance and keyword counts
- Chapter/section numbering continuity, duplicate numbering, and trailing dots
- Table of contents consistency with body headings
- Figure, table, and formula numbering
- Reference list numbering and in-text `[1]` citations
- Appendix numbering
- A4 page size, margins, header/footer distances readable from Word sections

### Limitations

- Final Word pagination, page numbers, field-updated table of contents, and rendered header/footer behavior
- Visual alignment of formula numbers
- Image clarity and continued-table layout
- Effective typography after complex Word style inheritance
- Academic quality, originality, or content correctness

### Windows Release Build

```powershell
.\scripts\build_windows_gui.ps1
```

Install build dependencies on the first run:

```powershell
.\scripts\build_windows_gui.ps1 -InstallDependencies
```

Local build outputs:

- Runnable app directory: `dist\tongji-thesis-checker\`
- Portable Windows archive in the `release\` directory, named `tongji-thesis-checker-windows-x64.zip`

This repository also includes a GitHub Actions workflow. Pushing a `v*` tag automatically builds the Windows archive and publishes it to GitHub Releases.

`build\tongji-thesis-checker\` is only a PyInstaller work directory and should not be used to launch the app.

### Privacy

- Runs locally by default
- Does not upload thesis files
- Does not collect thesis content
- Does not call external APIs
- Does not keep copies of input files unless the user explicitly chooses an output path

## License

Apache-2.0. See [LICENSE](LICENSE).
