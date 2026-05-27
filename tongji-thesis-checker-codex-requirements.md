# Codex开发要求：tongji-thesis-checker

## 0. 项目定位

项目名称固定为`tongji-thesis-checker`。当前版本优先实现同济大学研究生学位论文格式检查，规则来源为《同济大学研究生学位论文写作指南（2024年5月）》。

项目架构需要保留后续扩展到其他高校、学院或不同年份规范的可能性，但当前实现、默认规则、README说明和命令行示例均应以“同济大学2024版指南”为主，不要把项目泛化命名为`academic-thesis-checker`。

核心目标：开发一个可本地部署、可开源、默认不联网的`.docx`论文格式检查工具，能够检查文档结构、标题层级、目录一致性、图表公式编号、参考文献引用、摘要关键词、附录格式、模板残留和常见排版问题，并输出Markdown和HTML检查报告。

---

## 1. 总体要求

### 1.1 必须实现的基本能力

1. 支持读取`.docx`论文文件。
2. 支持输出命令行摘要、Markdown报告和HTML报告。
3. 支持规则配置文件，默认规则为`standards/tongji_2024.yaml`。
4. 支持将检查逻辑与学校规则配置分离。
5. 默认本地运行，不上传论文内容，不调用外部API。
6. 不强制依赖Microsoft Word。
7. 第一版优先实现高价值、可自动判断的问题，不追求100%还原Word版式。
8. 对无法可靠自动判断的项目，报告中标记为“需人工复核”，不能直接判定为错误。

### 1.2 当前边界

当前项目不是论文内容审稿工具，也不是AI润色工具。它只检查以下类型问题：

- 论文格式规范问题
- 编号和引用一致性问题
- 目录与正文标题一致性问题
- 摘要关键词等结构问题
- 参考文献引用编号问题
- 模板残留、TODO、占位符等明显低级错误
- 部分页边距、字体字号、段落格式等可从Word结构中读取的问题

---

## 2. 推荐技术栈

使用Python实现，便于本地部署和开源维护。

推荐依赖：

```text
Python 3.10+
python-docx
lxml
pydantic
typer
rich
jinja2
markdown
pytest
```

可选依赖：

```text
LibreOffice Headless：用于.doc转.docx，或后续生成PDF预览
Pillow：用于图片尺寸和分辨率辅助检查
FastAPI / Streamlit：后续Web界面
```

不要把Microsoft Word COM作为默认依赖。可以在Windows增强模式下提供可选支持，但项目必须能在无Word环境下运行。

---

## 3. 命令行接口要求

### 3.1 单文件检查

```bash
tongji-thesis-checker check \
  --input ./paper.docx \
  --standard ./standards/tongji_2024.yaml \
  --output-md ./report.md \
  --output-html ./report.html
```

### 3.2 使用默认同济规则

```bash
tongji-thesis-checker check --input ./paper.docx
```

默认行为：

- 使用`standards/tongji_2024.yaml`
- 在当前目录生成`tongji-thesis-report.md`
- 同时生成`tongji-thesis-report.html`

### 3.3 批量检查，第二阶段实现

```bash
tongji-thesis-checker check-dir \
  --input-dir ./papers \
  --output-dir ./reports
```

### 3.4 doc转换，第二阶段实现

```bash
tongji-thesis-checker convert \
  --input ./paper.doc \
  --output ./paper.docx
```

---

## 4. 项目目录结构

请按照下面结构初始化项目：

```text
tongji-thesis-checker/
  README.md
  LICENSE
  pyproject.toml
  tongji_thesis_checker/
    __init__.py
    cli.py
    document/
      __init__.py
      loader.py
      model.py
      docx_reader.py
      xml_reader.py
    rules/
      __init__.py
      base.py
      registry.py
      structure_rules.py
      page_rules.py
      heading_rules.py
      paragraph_rules.py
      figure_rules.py
      table_rules.py
      formula_rules.py
      reference_rules.py
      appendix_rules.py
      text_quality_rules.py
    standards/
      tongji_2024.yaml
    report/
      __init__.py
      models.py
      markdown_report.py
      html_report.py
      templates/
        report.html.j2
    utils/
      unit.py
      numbering.py
      regex.py
      libreoffice.py
  tests/
    test_heading_rules.py
    test_numbering.py
    test_references.py
    test_text_quality.py
    fixtures/
```

说明：

- 项目名固定为`tongji-thesis-checker`。
- Python包名使用`tongji_thesis_checker`。
- 规则配置目录使用`standards/`，为后续扩展其他高校保留接口。
- 当前只需要实现`tongji_2024.yaml`。
- 不要在第一版中引入复杂Web前端。

---

## 5. 核心数据模型

### 5.1 文档模型

```python
class ThesisDocument(BaseModel):
    path: str
    sections: list[SectionInfo]
    paragraphs: list[ParagraphInfo]
    tables: list[TableInfo]
    images: list[ImageInfo]
    headers: list[HeaderFooterInfo]
    footers: list[HeaderFooterInfo]
    toc_entries: list[TocEntry]
```

### 5.2 段落模型

```python
class ParagraphInfo(BaseModel):
    index: int
    text: str
    style_name: str | None
    detected_type: str | None
    outline_level: int | None
    font_name: str | None
    east_asia_font: str | None
    font_size_pt: float | None
    bold: bool | None
    alignment: str | None
    first_line_indent_pt: float | None
    line_spacing_pt: float | None
    space_before_pt: float | None
    space_after_pt: float | None
```

### 5.3 检查结果模型

```python
class CheckIssue(BaseModel):
    rule_id: str
    severity: Literal["ERROR", "WARNING", "INFO"]
    location: str | None
    message: str
    suggestion: str | None = None
    evidence: list[str] = []
```

### 5.4 规则抽象

```python
class CheckRule:
    rule_id: str
    name: str
    default_severity: str

    def check(self, document: ThesisDocument, config: RuleConfig) -> list[CheckIssue]:
        ...
```

---

## 6. 检查结果等级

检查报告中的每条问题必须包含严重程度。

```text
ERROR：明确违反指南要求，建议必须修改。
WARNING：可能不符合要求，或自动判断存在不确定性，建议人工确认。
INFO：优化建议，不一定必须修改。
PASS：通过，通常不逐条展示，只用于统计。
```

示例：

```json
{
  "severity": "ERROR",
  "rule_id": "FIGURE_NUMBER_DUPLICATED",
  "location": "第2章",
  "message": "检测到重复图编号：图2.2出现2次。",
  "suggestion": "请重新编号第2章图片，并同步更新正文引用。",
  "evidence": ["图2.2 SOVD报文帧", "图2.2 DoIP报文帧"]
}
```

---

## 7. 同济2024规则配置要求

默认规则文件为：

```text
tongji_thesis_checker/standards/tongji_2024.yaml
```

配置中至少包含：

```yaml
standard:
  id: tongji_2024
  name: 同济大学研究生学位论文写作指南
  version: 2024-05

page:
  paper_size: A4
  margin_top_cm: 2.54
  margin_bottom_cm: 2.54
  margin_left_cm: 3.17
  margin_right_cm: 3.17
  header_distance_cm: 2.0
  footer_distance_cm: 1.5
  gutter_cm: 0

body:
  chinese_font: 宋体
  english_font: Times New Roman
  size_pt: 12
  line_spacing_pt: 20
  first_line_indent_chars: 2
  alignment: both
  space_before_pt: 0
  space_after_pt: 0

headings:
  chapter:
    pattern: "^第[一二三四五六七八九十0-9]+章\\s+.+"
    chinese_font: 黑体
    size_pt: 16
    bold: true
    alignment: center
    space_before_pt: 24
    space_after_pt: 18
  level1:
    pattern: "^\\d+\\.\\d+\\s+.+"
    chinese_font: 黑体
    size_pt: 15
    space_before_pt: 24
    space_after_pt: 6
  level2:
    pattern: "^\\d+\\.\\d+\\.\\d+\\s+.+"
    chinese_font: 黑体
    size_pt: 14
    space_before_pt: 12
    space_after_pt: 6
  level3:
    pattern: "^\\d+\\.\\d+\\.\\d+\\.\\d+\\s+.+"
    chinese_font: 黑体
    size_pt: 12
    space_before_pt: 12
    space_after_pt: 6
```

注意：字号换算允许一定容差，例如±0.5pt。字体读取存在样式继承和中西文字体差异，无法确认时输出WARNING或人工复核项。

---

## 8. 论文组成结构检查

根据指南，论文一般应依次包含：

```text
1. 中文封面
2. 英文封面
3. 中文摘要
4. Abstract
5. 目录
6. 符号说明，可选
7. 正文，第1章、第2章……
8. 参考文献
9. 附录，可选
10. 致谢
11. 个人简历、在读期间发表的学术成果
12. 学位论文原创性声明
13. 学位论文版权使用授权书
```

检查要求：

1. 检查必要部分是否存在。
2. 检查顺序是否正确。
3. 符号说明和附录为可选项，缺失不报ERROR。
4. 检查是否存在模板残留文字：
   - 打印时删除
   - 论文封面说明
   - ××××
   - XXXXXXXXXXXXXXXX
   - 示例
   - 待补充
   - TODO
   - 此处插入
5. 检查是否存在重复的“摘要”“Abstract”“目录”等主要标题。
6. 报告中指出每个部分的起始段落位置。

---

## 9. 页面设置检查

检查以下项目：

1. 纸张是否为A4。
2. 上下页边距是否为2.54cm。
3. 左右页边距是否为3.17cm。
4. 页眉距离是否为2.0cm。
5. 页脚距离是否为1.5cm。
6. 装订线是否为0cm。
7. 是否存在多个section使用不同页面设置。

要求：

- 输出具体section编号。
- 如果无法读取某些页面设置，不报ERROR，改为WARNING并提示人工复核。

---

## 10. 页眉页码检查

检查以下项目：

1. 页眉是否从中文摘要开始。
2. 摘要至篇尾页眉是否为对应章节标题，如“摘要”“Abstract”“目录”“第1章 绪论”“参考文献”等。
3. 页眉字体是否符合要求：中文宋体五号，Abstract部分Times New Roman五号，居中。
4. 正文之前页码是否使用大写罗马数字。
5. 从第1章开始是否使用阿拉伯数字连续编号。
6. 页码是否居中。

注意：

Word页码通常是域代码，纯Python不一定能获得最终渲染页码。若无法准确判断，只输出“需人工复核”。

---

## 11. 标题格式与编号检查

### 11.1 标题格式

章标题：

```text
示例：第1章 绪论
字体：黑体
字号：三号，约16pt
加粗：是
对齐：居中
行距：单倍
段前：24磅
段后：18磅
章序号与章名之间空一个字符
```

一级节标题：

```text
示例：1.1 研究背景
字体：黑体
字号：小三，约15pt
段前：24磅
段后：6磅
序号与题名之间空一个字符
```

二级节标题：

```text
示例：1.1.1 研究背景
字体：黑体
字号：四号，约14pt
段前：12磅
段后：6磅
```

三级节标题：

```text
示例：1.1.1.1 研究背景
字体：黑体
字号：小四，约12pt
段前：12磅
段后：6磅
```

### 11.2 编号连续性

检查：

1. 章标题是否按第1章、第2章连续编号。
2. 一级节标题是否按1.1、1.2、1.3连续编号。
3. 二级节标题是否按1.1.1、1.1.2连续编号。
4. 三级节标题是否按1.1.1.1格式。
5. 不同层次标题末尾不得加点号，如`1.1.`应报警。
6. 检查目录中的标题编号与正文标题是否一致。
7. 检查同一编号是否重复。

---

## 12. 正文段落格式检查

普通正文段落要求：

```text
中文字体：宋体
英文字体：Times New Roman
字号：小四，约12pt
对齐：两端对齐
首行缩进：2字符
行距：20磅
段前段后：0磅
```

排除以下段落类型：

1. 标题
2. 图题
3. 表题
4. 公式编号
5. 参考文献
6. 附录标题
7. 代码块
8. 表格内部文字

第一版可以先只做抽样或按规则检测明显不一致的段落，不要因样式继承读取不完整而大量误报。

---

## 13. 摘要与Abstract检查

### 13.1 中文摘要

检查：

1. 是否存在“摘要”标题。
2. 标题是否为黑体三号加粗居中，段前24磅，段后18磅。
3. 摘要正文是否为宋体小四，行距20磅，段前段后0磅。
4. 是否包含“关键词：”。
5. 关键词数量是否为3—5个。
6. 摘要中是否出现图片、图表、表格或其他插图对象。
7. 摘要中若出现“如图”“如表”，提示人工确认。
8. 硕士论文摘要明显超过1000字时报警。

### 13.2 英文Abstract

检查：

1. 是否存在“Abstract”或“ABSTRACT”标题。
2. 标题字体是否为Arial三号加粗居中。
3. 正文字体是否为Times New Roman小四。
4. 是否包含“Key Words:”或“Keywords:”。
5. 英文关键词数量是否与中文关键词基本对应。

---

## 14. 目录检查

检查：

1. 是否存在目录。
2. 目录标题是否为黑体三号加粗居中，段前24磅，段后18磅。
3. 目录是否包含章、一级节、二级节。
4. 目录中的章节编号是否与正文一致。
5. 检查目录中是否存在重复编号。
6. 检查目录中是否存在明显跳号。
7. 页码是否明显缺失。
8. 检查附录在目录中的写法是否规范。

如果Word自动目录域无法解析，应读取目录区域中的纯文本进行规则检查。

---

## 15. 图题检查

图题要求：

```text
格式：图章号.序号 图名
示例：图3.1 非线性构形状态转移过程示意图
位置：图片下方
字体：宋体五号
对齐：居中
行距：单倍
段前：6磅
段后：12磅
```

检查：

1. 图题格式是否正确。
2. 图题是否位于图片下方。
3. 图编号是否按章节连续。
4. 是否存在重复图编号。
5. 是否存在跨章编号错误，例如第4章出现“图3.5”。
6. 正文中是否先引用后出现图。
7. 正文引用的“图x.x”是否在图题中存在。
8. 图题中的图名是否为空或过短。
9. 图片尺寸过小或疑似低分辨率时，输出INFO或WARNING提示人工复核。

---

## 16. 表题检查

表题要求：

```text
格式：表章号.序号 表名
示例：表3.1 试验参数设置
位置：表格上方
字体：宋体五号
对齐：居中
行距：单倍
段前：6磅
段后：6磅
```

检查：

1. 表题格式是否正确。
2. 表题是否位于表格上方。
3. 表编号是否按章节连续。
4. 是否存在重复表编号。
5. 是否存在跨章编号错误。
6. 正文中是否先引用后出现表。
7. 正文引用的“表x.x”是否在表题中存在。
8. 跨页表是否存在“续表”提示，这一项第一版可标记为人工复核。

---

## 17. 公式与表达式检查

检查：

1. 公式编号是否使用中文圆括号，例如`（3.2）`。
2. 公式编号是否按章节连续。
3. 是否存在重复公式编号。
4. 是否存在正文引用的公式编号未定义。
5. 是否存在公式编号格式混用，例如`式3.2`、`(3.2)`、`（3-2）`等。
6. 公式编号是否右对齐，若无法准确判断，输出人工复核。

---

## 18. 参考文献检查

检查：

1. 是否存在“参考文献”标题。
2. 参考文献标题格式是否同章标题。
3. 正文部分是否为宋体五号，英文Times New Roman五号。
4. 是否悬挂缩进2字符。
5. 行距是否16磅。
6. 段前段后是否0磅。
7. 参考文献是否按顺序编码。
8. 正文引用是否使用`[1]`、`[2]`等编号形式。
9. 是否存在正文引用编号但参考文献列表缺失。
10. 是否存在参考文献列表编号未在正文中引用。
11. 是否存在编号跳跃或重复。
12. 是否存在明显格式问题，例如作者名重复、年份缺失、期刊信息缺失、会议论文缺少页码等，作为WARNING或INFO输出。

第一版不需要完整实现GB/T 7714校验，但要完成编号一致性检查。

---

## 19. 附录检查

检查：

1. 附录序号是否使用A、B、C系列，如“附录A”“附录B”。
2. 每个附录是否有标题。
3. 附录中的图、表、公式编号是否使用A1、A2等系列。
4. 附录标题格式是否同章标题。
5. 附录正文是否宋体小四，英文Times New Roman小四，首行缩进2字符，行距20磅。
6. 如果出现“附录A.1”作为一级附录标题，提示可能不符合指南中“附录A、附录B”的写法，建议人工确认。

---

## 20. 致谢检查

检查：

1. 是否存在“致谢”。
2. 标题格式是否同章标题。
3. 正文是否为仿宋小四。
4. 是否两端对齐、首行缩进2字符、行距20磅。
5. 语言内容只做明显异常提示，不做价值判断。

---

## 21. 个人简历与学术成果检查

检查：

1. 是否存在“个人简历、在读期间发表的学术成果”或相近标题。
2. 标题格式是否同章标题。
3. 正文是否宋体五号，英文Times New Roman五号。
4. 行距是否16磅。
5. 段前段后是否0磅。
6. 学术论文格式是否接近参考文献格式，作为建议项输出。

---

## 22. 原创性声明与版权使用授权书检查

检查：

1. 是否存在“学位论文原创性声明”。
2. 是否存在“学位论文版权使用授权书”。
3. 是否包含作者签名、指导教师签名、日期等字段。
4. 是否仍包含模板占位内容，例如`XXXXXXXXXXXXXXXX`。
5. 不要求自动判断是否亲笔签名，只提示打印提交前需人工确认。

---

## 23. 明显文本问题检查

检查以下明显问题：

1. 模板残留：
   - 打印时删除
   - 论文封面说明
   - ××××
   - XXXXXXXX
   - 示例
   - 此处插入
   - 待补充
   - TODO
2. 编号占位：
   - 图x.x
   - 表x.x
   - 第x章
   - 2.x
   - 5.x
3. 重复字：
   - 的的
   - 和和
   - 张张详
4. 连续多个空段。
5. 连续多个空格。
6. 中文段落中大量使用英文逗号`,`、英文句号`.`。
7. 中英文标点混用。
8. 参考文献引用格式混乱。
9. 附录编号与正文编号混用。

注意：文本质量检查以低误报为优先，宁可少报，不要大量误报。

---

## 24. 报告输出要求

必须支持：

1. 控制台摘要
2. Markdown报告
3. HTML报告

报告必须包含：

```text
1. 文件名
2. 检查标准
3. 检查时间
4. 总问题数
5. ERROR数量
6. WARNING数量
7. INFO数量
8. 按章节分组的问题列表
9. 按规则类型分组的问题列表
10. 每条问题的位置、证据、建议修改方式
11. 需人工复核项目
```

Markdown报告结构：

```markdown
# tongji-thesis-checker检查报告

## 1. 检查概览

## 2. 主要问题摘要

## 3. 结构完整性检查

## 4. 页面与页眉页码检查

## 5. 标题与正文格式检查

## 6. 图表公式编号检查

## 7. 参考文献检查

## 8. 附录与后置部分检查

## 9. 明显文本问题检查

## 10. 需人工复核项目
```

HTML报告应使用Jinja2模板生成，第一版不需要复杂前端框架。

---

## 25. MVP优先级

第一版必须实现：

1. `.docx`读取。
2. 标题识别。
3. 论文组成部分识别。
4. 目录与正文标题一致性检查。
5. 章节编号连续性检查。
6. 图编号、表编号、公式编号重复和跳号检查。
7. 正文引用图、表、公式是否存在检查。
8. 摘要关键词数量检查。
9. 参考文献编号和正文引用一致性检查。
10. 模板残留和TODO类文本检查。
11. Markdown和HTML报告输出。
12. 基础pytest测试。

第二阶段实现：

1. 字体字号精确检查。
2. 页边距、页眉页脚、页码检查。
3. 段前段后、行距、缩进检查。
4. 图片清晰度辅助检查。
5. 批量检查。
6. `.doc`转`.docx`。
7. Web界面。

---

## 26. 开源部署要求

项目应满足：

1. 支持Windows、macOS、Linux。
2. 不强制依赖Microsoft Word。
3. 可通过`pip install`安装。
4. 提供`pyproject.toml`。
5. 提供`README.md`。
6. 提供`LICENSE`，建议使用MIT或Apache-2.0。
7. 提供示例输入和示例报告，但不要包含真实学生隐私信息。
8. 提供`Dockerfile`，第二阶段实现。
9. 默认不联网，不上传论文，不调用外部API。
10. 规则配置与检查逻辑分离，后续可新增其他学校规则文件。

---

## 27. README要求

README至少包含：

1. 项目简介。
2. 安装方式。
3. 命令行使用示例。
4. 支持的检查项。
5. 不支持或需人工复核的项目。
6. 同济2024规则说明。
7. 报告示例。
8. 项目架构说明。
9. 如何扩展其他学校规则。
10. 隐私说明。
11. 开发路线图。
12. 贡献指南。
13. License。

项目简介建议使用以下表述：

```text
tongji-thesis-checker is a local, open-source tool for checking Tongji University graduate theses. It validates .docx files against the official writing guide, covering structure, headings, figures, tables, formulas, references, abstracts, appendices, template residue, and common formatting issues, then generates Markdown and HTML reports.
```

---

## 28. 隐私与安全要求

必须在README中明确说明：

1. 工具默认本地运行。
2. 不上传论文文件。
3. 不收集论文内容。
4. 不调用外部API。
5. 不保留输入文件副本，除非用户显式指定输出目录。
6. Web版本如果后续实现，也必须支持本地单机部署。
7. 示例文件不得包含真实学生隐私、真实学号、未公开论文内容。

---

## 29. 重要技术限制说明

请在README和报告中明确说明：

1. Word文档最终分页、页码、目录域和部分页眉页脚内容依赖Word渲染结果，纯Python解析无法100%还原。
2. 工具用于辅助检查，不替代学校、学院或导师的最终格式审核。
3. 对于字体、字号、行距等项目，如果文档样式继承复杂，应尽可能读取最终样式；无法确认时输出“需人工复核”，不要直接判为错误。
4. 对学术内容质量，只检查明显问题，不做学术正确性判断。
5. 对图片清晰度、跨页表续表、公式右对齐等视觉问题，第一版主要提供人工复核提示。

---

## 30. 验收标准

MVP完成后应满足：

1. 能读取一篇真实`.docx`论文。
2. 能输出Markdown和HTML报告。
3. 能识别章节编号重复、跳号问题。
4. 能识别目录标题与正文标题不一致问题。
5. 能识别图表编号重复问题。
6. 能识别正文引用图表但未找到对应图表题的问题。
7. 能识别公式编号重复或正文引用未定义的问题。
8. 能识别摘要关键词数量异常。
9. 能识别参考文献引用编号缺失或未引用问题。
10. 能识别模板残留文字。
11. 能通过基础pytest测试。
12. 能通过README说明完成本地安装和运行。

---

## 31. 开发顺序建议

请按以下顺序实现：

1. 初始化项目结构和`pyproject.toml`。
2. 实现`.docx`读取和基础文档模型。
3. 实现标题识别与章节树构建。
4. 实现结构完整性检查。
5. 实现章节编号和目录一致性检查。
6. 实现图、表、公式编号和引用检查。
7. 实现摘要关键词检查。
8. 实现参考文献引用编号检查。
9. 实现模板残留与文本明显问题检查。
10. 实现Markdown报告。
11. 实现HTML报告。
12. 编写README。
13. 编写测试用例。

先完成可运行MVP，再逐步增强字体字号、页边距、页眉页码等复杂格式检查。
