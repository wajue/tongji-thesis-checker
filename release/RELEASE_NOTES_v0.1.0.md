# tongji-thesis-checker v0.1.0

首个公开版本，提供本地命令行检查器和 Windows 免安装图形界面。

## Highlights

- 支持 `.docx` 论文检查
- 支持 `.doc` 文件临时转换后检查
- 默认使用 `tongji_2024.yaml` 规则
- 生成 Markdown 和 HTML 报告
- Windows GUI 支持选择文件、显示进度、查看 ERROR/WARNING/INFO 数量、打开报告和输出目录
- GUI 明确提示：本工具为辅助检查工具，不替代学校、学院或导师的最终审核

## Windows 使用方式

1. 下载 `tongji-thesis-checker-windows-x64.zip`
2. 解压
3. 双击 `tongji-thesis-checker.exe`
4. 选择 `.docx` 或 `.doc` 论文文件
5. 检查完成后打开 HTML 报告

## Notes

- 第一版优先支持 Windows x64。
- `.doc` 转换需要 LibreOffice 或 Windows 上可用的 Microsoft Word。
- 本工具不会上传论文文件，也不会调用外部 API。
- Word 最终分页、页码、自动目录域和复杂样式继承仍需人工复核。
