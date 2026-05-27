from __future__ import annotations

import sys
import traceback
from dataclasses import dataclass
from pathlib import Path
from tempfile import gettempdir

from tongji_thesis_checker.checker import check_document, default_standard_path
from tongji_thesis_checker.report import render_html, render_markdown


@dataclass(slots=True)
class GuiCheckResult:
    markdown_path: Path
    html_path: Path
    error_count: int
    warning_count: int
    info_count: int


def run() -> int:
    try:
        from PySide6.QtCore import QThread, Qt, QUrl, Signal
        from PySide6.QtGui import QDesktopServices, QIcon
        from PySide6.QtWidgets import (
            QApplication,
            QFileDialog,
            QFrame,
            QHBoxLayout,
            QLabel,
            QMainWindow,
            QMessageBox,
            QPushButton,
            QProgressBar,
            QSizePolicy,
            QVBoxLayout,
            QWidget,
        )
    except ImportError as exc:
        message = (
            "无法加载 PySide6/Qt GUI 运行库。"
            "开发环境请运行：python -m pip install 'tongji-thesis-checker[gui]'；"
            "将自动使用基础兼容界面继续运行。"
        )
        _write_startup_log(message, traceback.format_exc())
        print(message)
        print(f"详细错误：{exc!r}")
        return _run_tkinter_fallback()

    class DropArea(QFrame):
        file_dropped = Signal(str)

        def __init__(self) -> None:
            super().__init__()
            self.setAcceptDrops(True)
            self.setObjectName("dropArea")
            self.setMinimumHeight(150)
            layout = QVBoxLayout(self)
            title = QLabel("拖拽 .docx 或 .doc 论文到这里")
            title.setAlignment(Qt.AlignCenter)
            title.setObjectName("dropTitle")
            subtitle = QLabel("或点击下方按钮选择文件")
            subtitle.setAlignment(Qt.AlignCenter)
            subtitle.setObjectName("dropSubtitle")
            layout.addStretch(1)
            layout.addWidget(title)
            layout.addWidget(subtitle)
            layout.addStretch(1)

        def dragEnterEvent(self, event) -> None:
            if _event_has_supported_word_file(event):
                event.acceptProposedAction()
            else:
                event.ignore()

        def dropEvent(self, event) -> None:
            urls = event.mimeData().urls()
            if not urls:
                return
            path = urls[0].toLocalFile()
            if _is_supported_word_file(path):
                self.file_dropped.emit(path)

    class CheckWorker(QThread):
        progress_changed = Signal(str, int)
        finished_ok = Signal(object)
        failed = Signal(str, str)

        def __init__(self, input_path: Path) -> None:
            super().__init__()
            self.input_path = input_path

        def run(self) -> None:
            try:
                output_dir = self.input_path.parent / "tongji-thesis-checker-reports"
                output_dir.mkdir(parents=True, exist_ok=True)
                stem = self.input_path.stem
                markdown_path = output_dir / f"{stem}-report.md"
                html_path = output_dir / f"{stem}-report.html"

                def on_progress(stage: str, current: int, total: int) -> None:
                    value = int((current / total) * 100) if total else 0
                    self.progress_changed.emit(stage, value)

                report = check_document(self.input_path, default_standard_path(), progress=on_progress)
                markdown_path.write_text(render_markdown(report), encoding="utf-8")
                html_path.write_text(render_html(report), encoding="utf-8")
                counts = report.counts
                self.progress_changed.emit("检查完成", 100)
                self.finished_ok.emit(
                    GuiCheckResult(
                        markdown_path=markdown_path,
                        html_path=html_path,
                        error_count=counts.get("ERROR", 0),
                        warning_count=counts.get("WARNING", 0),
                        info_count=counts.get("INFO", 0),
                    )
                )
            except Exception as exc:
                self.failed.emit(_friendly_error(exc), traceback.format_exc())

    class MainWindow(QMainWindow):
        def __init__(self) -> None:
            super().__init__()
            self.setWindowTitle("tongji-thesis-checker")
            self.resize(760, 520)
            self.selected_file: Path | None = None
            self.result: GuiCheckResult | None = None
            self.worker: CheckWorker | None = None

            root = QWidget()
            self.setCentralWidget(root)
            layout = QVBoxLayout(root)
            layout.setContentsMargins(28, 24, 28, 24)
            layout.setSpacing(16)

            title = QLabel("同济大学研究生学位论文格式检查")
            title.setObjectName("title")
            subtitle = QLabel("本工具为辅助检查工具，不替代学校、学院或导师的最终审核。")
            subtitle.setObjectName("subtitle")
            subtitle.setWordWrap(True)
            layout.addWidget(title)
            layout.addWidget(subtitle)

            self.drop_area = DropArea()
            self.drop_area.file_dropped.connect(self.set_file)
            layout.addWidget(self.drop_area)

            self.file_label = QLabel("尚未选择文件")
            self.file_label.setObjectName("fileLabel")
            self.file_label.setWordWrap(True)
            layout.addWidget(self.file_label)

            button_row = QHBoxLayout()
            self.choose_button = QPushButton("选择 Word 文件")
            self.choose_button.clicked.connect(self.choose_file)
            self.check_button = QPushButton("开始检查")
            self.check_button.setEnabled(False)
            self.check_button.clicked.connect(self.start_check)
            button_row.addWidget(self.choose_button)
            button_row.addWidget(self.check_button)
            layout.addLayout(button_row)

            self.stage_label = QLabel("等待开始")
            self.progress = QProgressBar()
            self.progress.setRange(0, 100)
            self.progress.setValue(0)
            layout.addWidget(self.stage_label)
            layout.addWidget(self.progress)

            stats_row = QHBoxLayout()
            self.error_label = _stat_label("ERROR", "0")
            self.warning_label = _stat_label("WARNING", "0")
            self.info_label = _stat_label("INFO", "0")
            stats_row.addWidget(self.error_label)
            stats_row.addWidget(self.warning_label)
            stats_row.addWidget(self.info_label)
            layout.addLayout(stats_row)

            action_row = QHBoxLayout()
            self.open_report_button = QPushButton("打开HTML报告")
            self.open_report_button.setEnabled(False)
            self.open_report_button.clicked.connect(self.open_report)
            self.open_dir_button = QPushButton("打开输出目录")
            self.open_dir_button.setEnabled(False)
            self.open_dir_button.clicked.connect(self.open_output_dir)
            action_row.addWidget(self.open_report_button)
            action_row.addWidget(self.open_dir_button)
            layout.addLayout(action_row)
            layout.addStretch(1)

            self.setStyleSheet(STYLE)

        def choose_file(self) -> None:
            path, _ = QFileDialog.getOpenFileName(self, "选择论文文件", "", "Word文档 (*.docx *.doc)")
            if path:
                self.set_file(path)

        def set_file(self, path: str) -> None:
            selected = Path(path)
            if not _is_supported_word_file(selected):
                QMessageBox.warning(self, "文件类型不支持", "当前版本请选择 .docx 或 .doc 文件。")
                return
            self.selected_file = selected
            self.result = None
            self.file_label.setText(str(selected))
            self.check_button.setEnabled(True)
            self.open_report_button.setEnabled(False)
            self.open_dir_button.setEnabled(False)
            self.stage_label.setText("已选择文件，等待检查")
            self.progress.setValue(0)
            self._set_counts(0, 0, 0)

        def start_check(self) -> None:
            if self.selected_file is None:
                return
            self._set_busy(True)
            self.stage_label.setText("准备检查")
            self.progress.setValue(0)
            self.worker = CheckWorker(self.selected_file)
            self.worker.progress_changed.connect(self.on_progress)
            self.worker.finished_ok.connect(self.on_finished)
            self.worker.failed.connect(self.on_failed)
            self.worker.start()

        def on_progress(self, stage: str, value: int) -> None:
            self.stage_label.setText(stage)
            self.progress.setValue(value)

        def on_finished(self, result: GuiCheckResult) -> None:
            self.result = result
            self._set_counts(result.error_count, result.warning_count, result.info_count)
            self.open_report_button.setEnabled(True)
            self.open_dir_button.setEnabled(True)
            self._set_busy(False)

        def on_failed(self, message: str, details: str) -> None:
            self.stage_label.setText("检查失败")
            self._set_busy(False)
            box = QMessageBox(self)
            box.setIcon(QMessageBox.Critical)
            box.setWindowTitle("检查失败")
            box.setText(message)
            box.setInformativeText("请确认文件未损坏、未被其他程序锁定，并且格式为 .docx 或 .doc。")
            box.setDetailedText(details)
            box.exec()

        def open_report(self) -> None:
            if self.result is not None:
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.result.html_path)))

        def open_output_dir(self) -> None:
            if self.result is not None:
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.result.html_path.parent)))

        def _set_counts(self, error: int, warning: int, info: int) -> None:
            self.error_label.setText(f"ERROR\n{error}")
            self.warning_label.setText(f"WARNING\n{warning}")
            self.info_label.setText(f"INFO\n{info}")

        def _set_busy(self, busy: bool) -> None:
            self.choose_button.setEnabled(not busy)
            self.check_button.setEnabled((not busy) and self.selected_file is not None)

    app = QApplication(sys.argv)
    app_icon = _app_icon_path()
    if app_icon.exists():
        app.setWindowIcon(QIcon(str(app_icon)))
    window = MainWindow()
    if app_icon.exists():
        window.setWindowIcon(QIcon(str(app_icon)))
    window.show()
    return app.exec()


def _event_has_supported_word_file(event) -> bool:
    return any(_is_supported_word_file(url.toLocalFile()) for url in event.mimeData().urls())


def _is_supported_word_file(path: str | Path) -> bool:
    return Path(path).suffix.lower() in {".docx", ".doc"}


def _app_icon_path() -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    return base / "icon" / "badge.png"


def _stat_label(name: str, value: str):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QLabel, QSizePolicy

    label = QLabel(f"{name}\n{value}")
    label.setAlignment(Qt.AlignCenter)
    label.setObjectName("stat")
    label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
    return label


def _friendly_error(exc: Exception) -> str:
    if isinstance(exc, FileNotFoundError):
        return "找不到所选文件。"
    if isinstance(exc, PermissionError):
        return "无法读取或写入文件，请检查文件权限或关闭正在占用该文件的程序。"
    if isinstance(exc, ValueError):
        return str(exc)
    return "检查过程中出现错误。"


def _write_startup_log(message: str, details: str) -> None:
    try:
        log_path = Path(gettempdir()) / "tongji-thesis-checker-gui.log"
        log_path.write_text(f"{message}\n\n{details}", encoding="utf-8")
    except Exception:
        pass


def _run_tkinter_fallback() -> int:
    import os
    import threading
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title("tongji-thesis-checker")
    root.geometry("720x480")
    root.minsize(640, 420)
    app_icon = _app_icon_path()
    if app_icon.exists():
        try:
            root.iconphoto(True, tk.PhotoImage(file=str(app_icon)))
        except tk.TclError:
            pass

    selected_file: dict[str, Path | None] = {"path": None}
    result: dict[str, GuiCheckResult | None] = {"value": None}

    frame = ttk.Frame(root, padding=24)
    frame.pack(fill=tk.BOTH, expand=True)

    title = ttk.Label(frame, text="同济大学研究生学位论文格式检查", font=("", 18, "bold"))
    title.pack(anchor=tk.W)
    subtitle = ttk.Label(
        frame,
        text="本工具为辅助检查工具，不替代学校、学院或导师的最终审核。",
        foreground="#555555",
        wraplength=640,
    )
    subtitle.pack(anchor=tk.W, pady=(6, 18))

    hint = ttk.Label(frame, text="当前使用基础兼容界面。请选择 .docx 或 .doc 文件后开始检查。", wraplength=640)
    hint.pack(anchor=tk.W, pady=(0, 12))

    file_var = tk.StringVar(value="尚未选择文件")
    file_label = ttk.Label(frame, textvariable=file_var, relief=tk.SOLID, padding=8, wraplength=640)
    file_label.pack(fill=tk.X, pady=(0, 12))

    stage_var = tk.StringVar(value="等待开始")
    progress_var = tk.IntVar(value=0)
    counts_var = tk.StringVar(value="ERROR 0    WARNING 0    INFO 0")

    def choose_file() -> None:
        path = filedialog.askopenfilename(title="选择论文文件", filetypes=[("Word文档", "*.docx *.doc")])
        if not path:
            return
        selected_file["path"] = Path(path)
        result["value"] = None
        file_var.set(path)
        stage_var.set("已选择文件，等待检查")
        progress_var.set(0)
        check_button.configure(state=tk.NORMAL)
        open_report_button.configure(state=tk.DISABLED)
        open_dir_button.configure(state=tk.DISABLED)

    def set_busy(busy: bool) -> None:
        state = tk.DISABLED if busy else tk.NORMAL
        choose_button.configure(state=state)
        check_button.configure(state=tk.DISABLED if busy or selected_file["path"] is None else tk.NORMAL)

    def start_check() -> None:
        input_path = selected_file["path"]
        if input_path is None:
            return
        set_busy(True)
        stage_var.set("准备检查")
        progress_var.set(0)

        def worker() -> None:
            try:
                output_dir = input_path.parent / "tongji-thesis-checker-reports"
                output_dir.mkdir(parents=True, exist_ok=True)
                markdown_path = output_dir / f"{input_path.stem}-report.md"
                html_path = output_dir / f"{input_path.stem}-report.html"

                def on_progress(stage: str, current: int, total: int) -> None:
                    value = int((current / total) * 100) if total else 0
                    root.after(0, lambda: (stage_var.set(stage), progress_var.set(value)))

                report = check_document(input_path, default_standard_path(), progress=on_progress)
                markdown_path.write_text(render_markdown(report), encoding="utf-8")
                html_path.write_text(render_html(report), encoding="utf-8")
                counts = report.counts
                gui_result = GuiCheckResult(
                    markdown_path=markdown_path,
                    html_path=html_path,
                    error_count=counts.get("ERROR", 0),
                    warning_count=counts.get("WARNING", 0),
                    info_count=counts.get("INFO", 0),
                )
                root.after(0, lambda: finish_ok(gui_result))
            except Exception as exc:
                details = traceback.format_exc()
                root.after(0, lambda: finish_failed(_friendly_error(exc), details))

        threading.Thread(target=worker, daemon=True).start()

    def finish_ok(gui_result: GuiCheckResult) -> None:
        result["value"] = gui_result
        counts_var.set(
            f"ERROR {gui_result.error_count}    WARNING {gui_result.warning_count}    INFO {gui_result.info_count}"
        )
        stage_var.set("检查完成")
        progress_var.set(100)
        open_report_button.configure(state=tk.NORMAL)
        open_dir_button.configure(state=tk.NORMAL)
        set_busy(False)

    def finish_failed(message: str, details: str) -> None:
        _write_startup_log(message, details)
        stage_var.set("检查失败")
        set_busy(False)
        messagebox.showerror("检查失败", f"{message}\n\n请确认文件未损坏、未被其他程序锁定，并且格式为 .docx 或 .doc。")

    def open_report() -> None:
        gui_result = result["value"]
        if gui_result is not None:
            os.startfile(gui_result.html_path)

    def open_output_dir() -> None:
        gui_result = result["value"]
        if gui_result is not None:
            os.startfile(gui_result.html_path.parent)

    buttons = ttk.Frame(frame)
    buttons.pack(fill=tk.X, pady=(0, 14))
    choose_button = ttk.Button(buttons, text="选择 Word 文件", command=choose_file)
    choose_button.pack(side=tk.LEFT)
    check_button = ttk.Button(buttons, text="开始检查", command=start_check, state=tk.DISABLED)
    check_button.pack(side=tk.LEFT, padx=(10, 0))

    ttk.Label(frame, textvariable=stage_var).pack(anchor=tk.W)
    ttk.Progressbar(frame, variable=progress_var, maximum=100).pack(fill=tk.X, pady=(6, 14))
    ttk.Label(frame, textvariable=counts_var, font=("", 12, "bold")).pack(anchor=tk.W, pady=(0, 14))

    actions = ttk.Frame(frame)
    actions.pack(fill=tk.X)
    open_report_button = ttk.Button(actions, text="打开HTML报告", command=open_report, state=tk.DISABLED)
    open_report_button.pack(side=tk.LEFT)
    open_dir_button = ttk.Button(actions, text="打开输出目录", command=open_output_dir, state=tk.DISABLED)
    open_dir_button.pack(side=tk.LEFT, padx=(10, 0))

    root.mainloop()
    return 0


STYLE = """
QWidget {
  font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
  font-size: 14px;
  color: #111827;
  background: #f8fafc;
}
QLabel#title {
  font-size: 24px;
  font-weight: 700;
}
QLabel#subtitle {
  color: #6b7280;
}
QLabel#fileLabel {
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  background: #ffffff;
}
QFrame#dropArea {
  border: 2px dashed #9ca3af;
  border-radius: 8px;
  background: #ffffff;
}
QLabel#dropTitle {
  font-size: 20px;
  font-weight: 600;
}
QLabel#dropSubtitle {
  color: #6b7280;
}
QPushButton {
  padding: 10px 14px;
  border-radius: 6px;
  border: 1px solid #9ca3af;
  background: #ffffff;
}
QPushButton:hover {
  background: #f3f4f6;
}
QPushButton:disabled {
  color: #9ca3af;
  background: #f3f4f6;
}
QProgressBar {
  height: 18px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  background: #ffffff;
  text-align: center;
}
QProgressBar::chunk {
  border-radius: 5px;
  background: #2563eb;
}
QLabel#stat {
  padding: 12px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  background: #ffffff;
  font-weight: 700;
}
"""


def main() -> int:
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
