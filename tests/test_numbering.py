from tongji_thesis_checker.utils.numbering import chinese_to_int, expand_reference_numbers
from tongji_thesis_checker.checker import check_document


def test_chinese_to_int():
    assert chinese_to_int("一") == 1
    assert chinese_to_int("十") == 10
    assert chinese_to_int("十二") == 12
    assert chinese_to_int("二十一") == 21
    assert chinese_to_int("3") == 3


def test_expand_reference_numbers():
    assert expand_reference_numbers("1, 3-5，7") == {1, 3, 4, 5, 7}


def test_check_document_progress_callback_smoke():
    stages = []

    def on_progress(stage, current, total):
        stages.append((stage, current, total))

    report = check_document("tests/fixtures/tongji_checker_smoke.docx", progress=on_progress)
    assert report.file_name == "tongji_checker_smoke.docx"
    assert stages
    assert stages[-1][0] == "生成检查结果"
