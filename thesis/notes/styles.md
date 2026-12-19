# Style sheet of the MRW3 working copy (T01)

Source: `thesis/inputs/MRW2_AntonAliaksandrau.docx` (never edited).
Working copy: `thesis/MRW3_AntonAliaksandrau.docx`. Rendered: `thesis/build/MRW3_latest.pdf` (26 pages, same as MRW2).

## Editing method (checked in T01)
1. Unpack with Python `zipfile` (not `unzip`).
2. Merge runs with `thesis/tools/docx_safe_merge_runs.py word/document.xml`, **not** the docx skill's
   `merge_runs.py`. The skill script also merges the field-code runs of the table of contents
   (`fldChar`/`instrText` into one run), and LibreOffice then renders the TOC page numbers in another font
   and spacing. The safe script merges only plain-text runs with identical `w:rPr`; after it, every page of
   the render is pixel-identical to the original (checked at 50 dpi, all 26 pages).
3. Edit `word/document.xml` as text. Do not pretty-print it.
4. Re-zip: `cd unpacked && zip -XrDy ../out.docx .`
5. Validate: docx skill `scripts/office/validate.py out.docx --original thesis/inputs/MRW2_AntonAliaksandrau.docx`.
   (Its "Paragraphs: 486 → 1" line is a counting artefact of the one-line XML; the real count stays 486.)
6. Render: docx skill `scripts/office/soffice.py --headless --convert-to pdf`, then `pdftoppm` the changed pages.
7. A test edit (new Thesis Body paragraph in 2.1) validated and rendered correctly; it was not kept.

The working copy is the MRW2 file after step 2 only (904 → 864 runs). Text, styles, numbering, media, headers,
footers and section settings are unchanged.

## Page and defaults
- A4 (11906 × 16838 twips); margins top/bottom 1134, left 1701, right 567 (2 / 1 / 3 / 1 cm); header/footer 567.
- Default font Times New Roman, 12 pt (`Normal`: sz 24, line 360 = 1.5 lines, after 120). Default language lt-LT;
  English runs often carry `<w:lang w:val="en-GB"/>`.

## Paragraph kinds and what to copy
| Kind | Copy this XML | Notes |
|---|---|---|
| Chapter heading (level 1) | `<w:pStyle w:val="Heading1"/>` | Bold 14 pt, keepNext. Number typed in text: `1. …`, `2. …`; unnumbered: `INTRODUCTION`, `Bibliography`. No list numbering on headings. |
| Section heading (level 2) | `<w:pStyle w:val="Heading2"/>` | Bold 12 pt, indent 360. Number typed in text: `1.2 Title` (no trailing dot). |
| Sub-section (level 3) | `<w:pStyle w:val="Heading3"/>` (exists, unused) **or** copy 2.3.x: pPr `spacing before=160 line=240 auto`, `ind left=720`; run `b`, `i`, color 0D0D0D | MRW2 uses direct formatting for 2.3.1–2.3.4, so they are not in the TOC. New level-3 headings should use `Heading3` (same look: bold italic, indent 720) so they reach the TOC. |
| Body text, Introduction and Chapter 1 | `<w:pStyle w:val="ThesisBody"/>` | First line 720, justified, 1.5 lines. |
| Body text, Chapter 2 | no style; pPr `<w:ind w:firstLine="720"/><w:jc w:val="both"/>` | Looks identical to Thesis Body. New text should use `ThesisBody`. |
| Intro lead-in label | `ThesisBody` + `<w:spacing w:before="240" w:after="240"/>`; first run `<w:b/><w:bCs/>` with text `Relevance. ` | Used for Relevance, Problem, Object, Aim, etc. |
| Numbered list (objectives) | `ListParagraph` + `<w:numPr><w:ilvl w:val="0"/><w:numId w:val="6"/></w:numPr>` | Decimal `1.`; abstractNum 15. |
| Bullet list | `ListParagraph` + `numId 9` (bullet, indent 720/360) | Chapter 2 bullets: `ThesisBody` + numId 10; product reviews in 1.12 use numIds 11–17 (one per product). New bullets: reuse numId 9. |
| Table caption (above table) | pPr `<w:spacing w:before="200" w:after="80" w:line="240" w:lineRule="auto"/>`; run 1 `<w:b/>` text `Table N. `; run 2 plain caption text | Left-aligned, no style. Sentence-case caption ending with a full stop. |
| Table | `tblStyle TableGrid`, `tblW 0 auto`, `jc center`, `tblLook 04A0` | Header cells `shd fill E8EEFB`, run `<w:b/><w:sz w:val="21"/>`; body cells pPr `spacing after=40`, run `sz 21` (10.5 pt). Explicit `tcW` dxa per cell. |
| Figure (image paragraph) | pPr `<w:jc w:val="center"/>` | Inline `wp:inline` drawing. |
| Figure caption (below figure) | `<w:pStyle w:val="ThesisFigureCaption"/>` (centred, 11 pt); run 1 `<w:b/><w:bCs/>` text `Fig. N.`; then ` Caption text.` | Fig. 2 uses direct formatting (spacing before 80, centred, sz 22) instead of the style; looks the same. New captions: use the style. |
| Algorithm caption | pPr `spacing before=120 after=40 line=240 auto`; run `<w:b/><w:color w:val="16203A"/><w:sz w:val="22"/>` text `Algorithm N. Title.` | |
| Pseudocode line | pPr `<w:spacing w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="360"/>`; run `<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="19"/>` | One paragraph per line; spacer after block: pPr `spacing after=40`, empty. |
| Bibliography entry | `<w:pStyle w:val="ThesisReference"/>` | Hanging 567, justified. APA 7, alphabetical. Plain text, no citation manager fields. |
| In-text citation | plain text `(Author, Year)`, `(A et al., Year; B & C, Year)` | APA 7. **Correction (T16b):** the MRW2 citations are Mendeley Cite content controls (`w:sdt` tagged `MENDELEY_CITATION_v3`), and the Bibliography is one `MENDELEY_BIBLIOGRAPHY` control. New citations are plain text. Do not refresh Mendeley (see STATE Q9). |

## Fields
- Table of contents: one `TOC` field (`\o "1-3"`, `TOC1`–`TOC3` styles) with `PAGEREF _Toc…` entries; every Heading1–3
  paragraph carries a `_Toc` bookmark (T18b added 31 missing ones, named `_Toc91000001`…). LibreOffice does **not**
  refresh the field, so after heading or page changes run `thesis/tools/rebuild_front_lists.py UNPACKED PDF` twice
  (render in between) to rewrite the cached TOC entries; in Word, Update field → entire table does the same.
- "Table of Figures" and "List of Tables" (added in T18b) are typed text, one entry per `Fig. N.` / `Table N.` caption,
  page numbers = PDF page index of the LibreOffice render; rebuilt by the same script. The old single entry
  (`Figure 1. …` with a hyperlink to a SharePoint editing URL, relationship rId9) was replaced and rId9 removed.

## Known inconsistencies in MRW2 (for T02/T18, not fixed in T01)
1. Section 1.1 heading lacks its number: `Human Factors in Cybersecurity` (all other sections are numbered).
2. Chapter 1 title has `ON` and `And` in odd capitals: `Literature Review ON Behavioural … And Recommendations`.
3. Table of Figures lists only Figure 1, spelled `Figure 1.` instead of `Fig. 1.`; Fig. 2 and Tables 1–3 are not listed.
4. Sub-sections 2.3.1–2.3.4 use direct formatting, not `Heading3`, so they are missing from the TOC.
5. Chapter 2 body paragraphs use direct formatting instead of `ThesisBody` (same appearance).
6. The last bibliography paragraph is an empty pasted paragraph with `divId` and hanging indent 480.
7. Some body text uses first person (`I can …` in Chapter 2); GOAL D1 asks for plain impersonal wording.

## Appendix and table numbering (T18d, 2026-12-19)
- "Appendix A. …" is a `Heading1` with `pageBreakBefore` placed after the Mendeley Bibliography content control
  (between `</w:sdt>` and the final `w:sectPr`); its sections A.1, A.2 are `Heading2`. Appendix tables are numbered
  "Table A1." and are listed after the body tables in the List of Tables.
- After moving, adding or deleting a body table, run `thesis/tools/renumber_tables.py UNPACKED/word/document.xml`
  (captions and in-text "Table N" references in one pass; a new table can be given a temporary caption number
  such as 99), then `rebuild_front_lists.py` twice.
