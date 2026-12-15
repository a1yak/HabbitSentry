"""Conservative run merger for the MRW3 working copy (T01).

The docx skill's merge_runs.py also merges field-code runs (fldChar /
instrText) into one run. LibreOffice then renders the table-of-contents
page numbers in a different font and spacing. This script merges only
adjacent runs that hold nothing but one <w:t> and have identical <w:rPr>,
and drops <w:proofErr/> markers, so field codes are never touched.

Usage: python docx_safe_merge_runs.py unpacked/word/document.xml
"""
import re
import sys

RUN = re.compile(
    r'<w:r(?: [^>]*)?>'
    r'(?P<rpr><w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?'
    r'<w:t(?: xml:space="preserve")?>(?P<text>[^<]*)</w:t>'
    r'</w:r>',
    re.S,
)


def merge(xml: str) -> tuple[str, int]:
    xml = re.sub(r'<w:proofErr [^>]*/>', '', xml)
    out, pos, merged = [], 0, 0
    for m in RUN.finditer(xml):
        out.append((xml[pos:m.start()], m))
        pos = m.end()
    tail = xml[pos:]
    result, i = [], 0
    while i < len(out):
        gap, m = out[i]
        result.append(gap)
        rpr, text = m.group('rpr') or '', m.group('text')
        j = i + 1
        while j < len(out) and out[j][0] == '' and (out[j][1].group('rpr') or '') == rpr:
            text += out[j][1].group('text')
            j += 1
            merged += 1
        result.append(f'<w:r>{rpr}<w:t xml:space="preserve">{text}</w:t></w:r>' if j > i + 1 else m.group(0))
        i = j
    result.append(tail)
    return ''.join(result), merged


if __name__ == '__main__':
    path = sys.argv[1]
    with open(path, encoding='utf-8') as f:
        xml = f.read()
    new, n = merge(xml)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new)
    print(f'merged {n} runs')
