#!/usr/bin/env python3
"""Validate structural rules for a Chinese academic review paper in Markdown."""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple


ALLOWED_TITLE_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fffA-Za-z0-9]")
HEADING_RE = re.compile(r"^(#{2,6})\s+(.+?)\s*$")
CITATION_RE = re.compile(r"\[(\d+(?:\s*[-,]\s*\d+)*)\]")
REFERENCE_RE = re.compile(r"^\[(\d+)\]\s+\S")
BIBLIOGRAPHIC_YEAR_RE = re.compile(r",\s*((?:19|20)\d{2})\s*,")
CLOSING_TOPIC_TERMS = ("展望", "建议", "问题", "瓶颈", "挑战")
DISPLAY_DOI_RE = re.compile(
    r"\bDOI\b|doi\.org/|10\.\d{4,9}/[-._;()/:A-Za-z0-9]+",
    re.IGNORECASE,
)


def content_length(text: str) -> int:
    return len(ALLOWED_TITLE_RE.findall(text))


def remove_frontmatter(lines: Sequence[str]) -> List[Tuple[int, str]]:
    result = list(enumerate(lines, 1))
    if result and result[0][1].strip() == "---":
        for index, (line_no, line) in enumerate(result[1:], 1):
            if line.strip() == "---":
                return result[index + 1 :]
    return result


def find_heading(lines: Sequence[str], heading: str) -> int:
    target = f"## {heading}".strip().lower()
    for index, line in enumerate(lines):
        if line.strip().lower() == target:
            return index
    return -1


def split_references(lines: Sequence[str]) -> Tuple[Sequence[str], Sequence[str]]:
    for index, line in enumerate(lines):
        if line.strip() == "## 参考文献":
            return lines[:index], lines[index + 1 :]
    return lines, []


def expand_citation(token: str) -> Iterable[int]:
    for part in token.split(","):
        part = part.strip()
        if "-" in part:
            left, right = [int(value.strip()) for value in part.split("-", 1)]
            if left <= right:
                yield from range(left, right + 1)
            else:
                yield from range(right, left + 1)
        else:
            yield int(part)


def abstract_text(lines: Sequence[str], heading: str) -> str:
    start = find_heading(lines, heading)
    if start < 0:
        return ""
    collected: List[str] = []
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        stripped = line.strip()
        if stripped and not stripped.startswith("**"):
            collected.append(stripped)
    return " ".join(collected)


def keyword_parts(lines: Sequence[str], label: str) -> Tuple[bool, int]:
    prefix = f"**{label}**"
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(prefix):
            rest = stripped[len(prefix) :].strip()
            separator = "；" if label.startswith("关键") else ";"
            items = [item.strip() for item in rest.split(separator) if item.strip()]
            return True, len(items)
    return False, 0


def first_new_citation_order(text: str) -> List[int]:
    seen = set()
    order: List[int] = []
    for match in CITATION_RE.finditer(text):
        for number in expand_citation(match.group(1)):
            if number not in seen:
                seen.add(number)
                order.append(number)
    return order


def subsection_structure_errors(
    body: Sequence[str],
    line_numbers: Sequence[int],
) -> List[str]:
    errors: List[str] = []
    main_headings: List[Tuple[int, int, str]] = []

    for index, line in enumerate(body):
        heading = re.match(r"^##\s+(.+?)\s*$", line.strip())
        if not heading:
            continue
        title = heading.group(1).strip()
        if title.lower() in {"摘要", "abstract"}:
            continue
        main_headings.append((index, line_numbers[index], title))

    for section_index, (start, line_no, title) in enumerate(main_headings):
        if any(
            term in title
            for term in ("引言", "前言", "绪论", "结论", "展望", "结语")
        ):
            continue

        end = (
            main_headings[section_index + 1][0]
            if section_index + 1 < len(main_headings)
            else len(body)
        )
        subsection_indexes = [
            index
            for index in range(start + 1, end)
            if re.match(r"^###\s+\S", body[index].strip())
        ]

        if not subsection_indexes:
            errors.append(
                f"第 {line_no} 行正文部分“{title}”没有二级标题。"
                "除引言和结论、展望、结语等结尾收束节外，"
                "每个正文部分都需要用二级标题划分主题并写出对应内容。"
            )
            continue

        for subsection_index in subsection_indexes:
            subsection_title = re.sub(
                r"^###\s+",
                "",
                body[subsection_index].strip(),
            )
            content_end = end
            for index in range(subsection_index + 1, end):
                stripped = body[index].strip()
                if stripped.startswith("### ") or stripped.startswith("## "):
                    content_end = index
                    break

            has_content = any(
                body[index].strip() and not body[index].lstrip().startswith("#")
                for index in range(subsection_index + 1, content_end)
            )
            if not has_content:
                errors.append(
                    f"第 {line_numbers[subsection_index]} 行二级标题"
                    f"“{subsection_title}”后没有内容。每个二级标题下都需要写出对应正文。"
                )

    return errors


def validate(
    path: Path,
    title_min: int,
    title_max: int,
    keywords: int,
    recent_years: int,
    current_year: int,
) -> List[str]:
    errors: List[str] = []
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    indexed = remove_frontmatter(raw_lines)
    lines = [line for _, line in indexed]
    line_numbers = [number for number, _ in indexed]
    body, reference_lines = split_references(lines)

    title_entries = [
        (line_numbers[index], line[2:].strip())
        for index, line in enumerate(lines)
        if line.startswith("# ")
    ]
    if len(title_entries) != 1:
        errors.append("标题检查失败。论文必须且只能有一个一级 Markdown 标题。")
    else:
        _, title = title_entries[0]
        length = content_length(title)
        if not title_min <= length <= title_max:
            errors.append(
                f"标题字数不符合要求。当前按汉字、字母和数字计为 {length}，"
                f"要求为 {title_min} 至 {title_max}。"
            )
        if re.search(r"[:：—–-]", title):
            errors.append("标题中不能使用冒号、破折号或连接号式副标题。")

    prohibited = re.compile(r"[:：—–]|--")
    reference_set = {line.strip() for line in reference_lines}
    for line_no, line in zip(line_numbers, lines):
        if line.startswith("# ") or re.match(
            r"^\*\*(?:关键词：|Keywords:)\*\*", line
        ):
            continue
        if line in reference_set:
            continue
        heading = HEADING_RE.match(line)
        if heading and prohibited.search(heading.group(2)):
            errors.append(f"第 {line_no} 行标题使用了冒号或破折号。")
        elif not heading and prohibited.search(line):
            errors.append(f"第 {line_no} 行正文使用了冒号或破折号式表达。")

    if not abstract_text(body, "摘要"):
        errors.append("缺少非空中文摘要，或摘要标题不是“## 摘要”。")
    if not abstract_text(body, "Abstract"):
        errors.append("缺少非空英文摘要，或摘要标题不是“## Abstract”。")

    for label, language in (("关键词：", "中文"), ("Keywords:", "英文")):
        found, count = keyword_parts(body, label)
        if not found:
            expected = "**关键词：**" if language == "中文" else "**Keywords:**"
            errors.append(f"缺少{language}关键词标签。应使用 {expected} 并使标签后带冒号。")
        elif count != keywords:
            errors.append(
                f"{language}关键词数量为 {count}，要求为 {keywords} 个。"
            )

    reference_numbers: List[int] = []
    for line in reference_lines:
        match = REFERENCE_RE.match(line.strip())
        if match:
            reference_numbers.append(int(match.group(1)))
    expected_references = list(range(1, len(reference_numbers) + 1))
    if reference_numbers != expected_references:
        errors.append(
            "文后参考文献编号必须从 1 开始连续排列。当前为 "
            + (", ".join(map(str, reference_numbers)) or "空")
            + "。"
        )

    for line in reference_lines:
        match = REFERENCE_RE.match(line.strip())
        if match and DISPLAY_DOI_RE.search(line):
            errors.append(
                f"参考文献[{match.group(1)}]在主文中显示了 DOI。"
                "DOI 应保存在独立的“参考文献与DOI清单”中，主文参考文献不显示 DOI "
                "或 doi.org 链接。"
            )

    if recent_years > 0 and reference_numbers:
        earliest_year = current_year - recent_years + 1
        for reference_number in reference_numbers:
            entry = next(
                (
                    line.strip()
                    for line in reference_lines
                    if (match := REFERENCE_RE.match(line.strip()))
                    and int(match.group(1)) == reference_number
                ),
                "",
            )
            year_match = BIBLIOGRAPHIC_YEAR_RE.search(entry)
            if not year_match:
                errors.append(
                    f"参考文献[{reference_number}]未找到可识别的出版年份，"
                    "无法完成时间范围校验。"
                )
            elif int(year_match.group(1)) < earliest_year:
                errors.append(
                    f"参考文献[{reference_number}]出版于{year_match.group(1)}年，"
                    f"早于近{recent_years}年窗口的起始年份{earliest_year}年。"
                )

    section_headings: List[Tuple[int, str]] = []
    for line_no, line in zip(line_numbers, body):
        heading = HEADING_RE.match(line)
        if not heading or len(heading.group(1)) != 2:
            continue
        section_title = heading.group(2).strip()
        if section_title.lower() in {"摘要", "abstract"}:
            continue
        section_headings.append((line_no, section_title))
        if "研究进展" in section_title:
            errors.append(
                f"第 {line_no} 行正文标题“{section_title}”照搬了总题式后缀。"
                "正文标题应直接标明本节主题，不写“某某研究进展”。"
            )

    for index, (line_no, section_title) in enumerate(section_headings):
        if "结论" not in section_title:
            continue
        neighbor_indexes = (index - 1, index + 1)
        for neighbor_index in neighbor_indexes:
            if not 0 <= neighbor_index < len(section_headings):
                continue
            neighbor_line, neighbor_title = section_headings[neighbor_index]
            if any(term in neighbor_title for term in CLOSING_TOPIC_TERMS):
                errors.append(
                    f"第 {line_no} 行“{section_title}”与第 {neighbor_line} 行"
                    f"“{neighbor_title}”属于相邻的结尾内容，应按实际内容合并为"
                    "“结论与建议”或“结论与展望”等收束节。"
                )

    errors.extend(subsection_structure_errors(body, line_numbers))

    body_text = "\n".join(body)
    citation_order = first_new_citation_order(body_text)
    expected_citations = list(range(1, len(citation_order) + 1))
    if citation_order != expected_citations:
        errors.append(
            "正文首次引用顺序不符合 1、2、3 的连续顺序。当前顺序为 "
            + (", ".join(map(str, citation_order)) or "空")
            + "。"
        )
    if citation_order and reference_numbers:
        missing_entries = sorted(set(citation_order) - set(reference_numbers))
        uncited = sorted(set(reference_numbers) - set(citation_order))
        if missing_entries:
            errors.append(
                "正文引用了文后不存在的文献编号 "
                + ", ".join(map(str, missing_entries))
                + "。"
            )
        if uncited:
            errors.append(
                "以下文后文献未在正文引用 "
                + ", ".join(map(str, uncited))
                + "。"
            )
    elif reference_numbers and not citation_order:
        errors.append("存在参考文献表，但正文未发现数字引用。")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="校验中文综述论文的标题、双语摘要、关键词和引用顺序。"
    )
    parser.add_argument("paper", type=Path, help="Markdown 论文文件路径")
    parser.add_argument("--title-min", type=int, default=10)
    parser.add_argument("--title-max", type=int, default=20)
    parser.add_argument("--keywords", type=int, default=5)
    parser.add_argument(
        "--recent-years",
        type=int,
        default=5,
        help="参考文献须位于最近多少个日历年中；设为0可关闭检查。",
    )
    parser.add_argument(
        "--current-year",
        type=int,
        default=date.today().year,
        help="近N年检查采用当前年份，默认取系统年份。",
    )
    args = parser.parse_args()

    if not args.paper.is_file():
        print(f"FAIL: 找不到论文文件 {args.paper}")
        return 1
    errors = validate(
        args.paper,
        args.title_min,
        args.title_max,
        args.keywords,
        args.recent_years,
        args.current_year,
    )
    if errors:
        print(f"FAIL: {args.paper}")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"PASS: {args.paper}")
    year_summary = (
        f"近{args.recent_years}年参考文献"
        if args.recent_years > 0
        else "参考文献年份检查已关闭"
    )
    print(
        f"已通过标题 {args.title_min}-{args.title_max} 字、双语摘要、"
        f"{args.keywords} 个双语关键词、{year_summary}、"
        "标点限制、正文标题与结尾收束结构、二级标题及对应内容、"
        "主文参考文献 DOI 分离和顺序引用校验。"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
