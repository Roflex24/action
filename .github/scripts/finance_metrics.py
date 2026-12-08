import argparse
import json
import shutil
from pathlib import Path
from subprocess import check_output


START = "<!-- finance-metrics:start -->"
END = "<!-- finance-metrics:end -->"


def collect_metrics(finance):
    cloc = shutil.which("cloc")
    if cloc is None:
        raise SystemExit("Install cloc before generating finance metrics.")

    java_files = check_output(["git", "ls-files", "-z", "--", "*.java"], cwd=finance)
    counter = Path(__file__).with_name("CountJavaClasses.java").resolve()
    classes = int(check_output(["java", str(counter)], input=java_files, cwd=finance))

    report = check_output(
        [cloc, "--vcs=git", "--skip-uniqueness", "--exclude-lang=Markdown,Text", "--json", "--quiet"],
        cwd=finance,
    )
    return classes, json.loads(report)["SUM"]["code"]


def update_readme(readme, classes, code_lines):
    block = f"""{START}
## Статистика репозитория

| Показатель | Значение |
| --- | ---: |
| Java-классы | {classes} |
| Строки кода | {code_lines} |

Подсчёт включает именованные объявления `class`, в том числе вложенные и тестовые классы.
`cloc` считает строки в отслеживаемых Git файлах, включая тесты и конфигурацию,
без пустых строк, комментариев и текстовой документации.
{END}"""

    current = readme.read_bytes().decode("utf-8") if readme.exists() else ""
    if not current:
        current = "# Метрики finance\n\nИсточник данных [Roflex24/finance](https://github.com/Roflex24/finance).\n"

    newline = "\r\n" if "\r\n" in current else "\n"
    block = block.replace("\n", newline)
    before, start, after = current.partition(START)
    if start:
        _, end, suffix = after.partition(END)
        if not end or current.count(START) != 1 or current.count(END) != 1:
            raise SystemExit("Invalid finance metrics markers in the README.")
        updated = before + block + suffix
    else:
        if END in current:
            raise SystemExit("Invalid finance metrics markers in the README.")
        separator = newline if current.endswith(newline) else newline * 2
        updated = current + separator + block + newline

    if updated != current:
        readme.write_bytes(updated.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description="Update README statistics for a finance checkout.")
    parser.add_argument("finance", type=Path)
    parser.add_argument("readme", type=Path)
    args = parser.parse_args()
    update_readme(args.readme, *collect_metrics(args.finance))


if __name__ == "__main__":
    main()
