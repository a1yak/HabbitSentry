# Mendeley import files for the MRW3 references (T24)

The report's MRW2 citations and its Bibliography are Mendeley Cite content controls, but the 36 references
added in MRW3 and the corrections to 9 MRW2 references are plain text (Q9 in `thesis/STATE.md`). Pressing
**Refresh** in Mendeley Cite before the steps below would rebuild the Bibliography from the Mendeley library
and drop the new entries. These files let you put everything into Mendeley first.

| File | What it holds |
|---|---|
| `mrw3_new_references.ris` / `.bib` | The 36 references added in MRW3 (checked in T15 and on 2027-01-01, see `thesis/notes/reference_check.md`) |
| `mrw2_corrected_references.ris` / `.bib` | 9 MRW2 references whose details were corrected in T16b (your Mendeley library still has the old versions) |
| `citation_map.md` | Every place where these 43 references are cited in the report (section and surrounding text), and whether the citation is plain text or already a Mendeley citation |
| `build_reference_exports.py` | Rebuilds all of the above from the working copy; stops with an error if a title, DOI/URL or first author does not match the report's Bibliography |

The RIS and BibTeX files hold the same data; RIS is the recommended one. The 26 references of
December 2026 and the 9 corrected ones were checked with the `rispy` and `bibtexparser` parsers; the 8 added
on 2027-01-01 (product pages of Table 1 and the Qwen3 report) come from the same script.

## Steps in Mendeley Reference Manager and Word

1. In Mendeley Reference Manager, optionally create a collection, e.g. "MRW3".
2. **+ Add references → Import library → RIS** and choose `mrw3_new_references.ris`
   (steps as in the UCL library guide: https://library-guides.ucl.ac.uk/mendeley/adding-refs-from-another-package).
3. For the 9 corrected MRW2 references, either edit the existing items by hand using the table at the end of
   `citation_map.md`, or import `mrw2_corrected_references.ris` and then merge or delete the old duplicates
   (Mendeley's duplicate check offers to merge). Keep the item that is already linked to your Word citations,
   but with the corrected details, so that the MRW2 citations keep working.
4. Check these items after import, because their types have no exact Mendeley equivalent:
   - **GDPR2016**: imported as a statute; authors are two organisations ("European Parliament",
     "Council of the European Union"). Make sure Mendeley did not split them into first and last names.
   - **Presidio**: software, no year (APA "n.d."), author is the organisation "Presidio", version 2.2.366.
   - **Litvinaitis2026**: a conference poster (imported as Generic); the APA text should end with
     "[Poster presentation]. 17th Conference on Data Analysis Methods for Software Systems (DAMSS 2026),
     Druskininkai, Lithuania".
   - **Verizon2024, IBM2025, ENISA2019**: reports with an organisation as author.
5. In Word, go through `citation_map.md` top to bottom. For every row marked "plain text", delete the typed
   citation and insert the same reference with Mendeley Cite. The rows marked "Mendeley control" are already
   Mendeley citations: they update themselves once the library item is corrected (step 3).
6. Only then press **Refresh** in Mendeley Cite, and compare the new Bibliography with the current one
   (63 entries). Mendeley's APA style may differ in small details such as capitalisation of titles.

## Rebuild

```
python3 thesis/references/build_reference_exports.py
```

Run it again after any change to the report's Bibliography; it needs only the Python standard library.
