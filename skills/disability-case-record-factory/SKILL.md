---
name: disability-case-record-factory
description: Generate formal Taiwan disability-service-center case records from a user-provided folder of collected materials, transcripts, notes, case basics, service histories, and network-meeting content. Use when the user invokes this skill, mentions 身障中心個案紀錄, 身心障礙服務中心個案紀錄, 個案評估報告, 家庭訪視紀錄, 網絡會議紀錄, 升降級評估, 結案報告, or asks Codex to read a folder and rewrite messy source materials into the user's established social-work wording and report structure.
---

# Disability Case Record Factory

## Core Rule

Treat the user-provided case folder as the source of facts, and this skill's references as the source of structure, wording, and safety rules. The task is not generic summarization: convert collected materials into a usable 身障中心個案紀錄 or 評估報告 draft that separates facts, statements, observations, professional assessment, resource gaps, and follow-up work.

Never store private case data inside this skill. Read case materials only from the folder the user provides in the current task.

## Privacy Boundary

Before installing, syncing, or uploading this skill to GitHub or any shared library, verify that the skill folder contains only reusable instructions, templates, checklists, examples, and scripts. Do not include source case folders, generated case drafts, real DOCX/PDF examples, OCR transcripts, screenshots, `.env` files, logs, cache folders, or any record containing names, phone numbers, addresses, case numbers, ID numbers, medical record numbers, or other row-level private data.

If the user asks to preserve a real example, first transform it into a synthetic or fully de-identified example and clearly remove identifiers before it is added to `references/examples/`.

## Workflow

1. Confirm the source folder and output target.
   - If the user gives a folder path, inspect files immediately.
   - If no report type is specified, infer it from `references/05_報告類型判斷規則.md`.
   - If the user requests Word/DOCX output, use the `doc` or `common-document-factory` workflow after the Markdown draft is coherent.

2. Inventory the source materials.
   - Prefer `scripts/collect_case_sources.py <folder>` to list files and extract readable text from `.md`, `.txt`, `.csv`, and `.docx`.
   - Also read any `.pdf.txt` OCR/transcript files directly.
   - If a `.pdf`, image, or scanned file cannot be extracted, report it as a limitation and continue with readable sources.

3. Load only the needed references.
   - Always use `references/02_詞彙與論述方式指引.md`, `references/04_逐字稿與雜亂資料處理規則.md`, and `references/07_禁止推論與品質檢核.md`.
   - Use `references/03_資料欄位對應表.md` when basic data, birthday, disability proof, household, welfare, medical, or resource fields appear.
   - Use `references/01_報告格式規格.md` for full assessment reports, complex cases, or when sections feel under-specified.
   - Use `references/06_去識別化規則.md` for examples, teaching, testing, external sharing, or any unclear privacy context.
   - Load one template from `references/templates/` based on the report type. Do not load every template unless classification is unclear.
   - Use `references/checklists/待補資料檢核表.md` and `references/checklists/完稿前品質檢查表.md` before final output.
   - Load `references/examples/` only when a concrete phrasing example is needed.

4. Build a source map before writing.
   - Classify materials into: 基本資料, 案件來源, 本次事件, 過往服務歷程, 家庭與照顧, 居住與環境, 健康與醫療, 福利與資源, 風險與需求, 後續處遇與分工, 待確認資料.
   - Preserve information source labels such as 案主表示, 案母表示, 居服員表示, 醫療團隊表示, 依本次訪視觀察, 本中心評估.
   - If sources conflict, do not reconcile by guessing; keep the conflict and list it under 待補資料與待確認事項.

5. Draft in the user's record voice.
   - Use the structure: 事實來源 + 案主/家庭現況 + 問題或限制 + 已介入資源 + 仍存在風險或待處理事項 + 後續處遇方向.
   - Prefer phrases such as 目前, 惟, 仍, 後續, 依本次訪視可見, 本中心評估, 尚待釐清.
   - Convert oral or emotional wording into observable service language.
   - Do not use child-protection terms such as 施虐者, 安置, 責付, 停止親權, or 強制親職教育 unless the source materials clearly establish that system context.

6. Quality-check before responding.
   - Verify the draft explains why the case needs service, what facts are known, what risks/needs exist, what resources are already involved, what remains missing, and who should do what next.
   - Check that facts, statements, observations, and assessments are not mixed.
   - Replace unsupported certainty with 尚待確認, 初步評估, 疑似, or 依目前資料可見.
   - Add 待補資料與待確認事項 whenever data is incomplete.

7. When preparing the skill itself for sharing.
   - Run a privacy scan over the skill folder for phone numbers, ID numbers, case numbers, names, addresses, and generated outputs.
   - Remove `__pycache__`, temporary files, extracted source text, and any case-specific output.
   - Upload only the skill mechanism, never the user's current case materials.

## Report Type Selection

Use the user's specified type first. Otherwise:

- 初評紀錄: new case, referral, first contact, opening/service-level decision.
- 家庭訪視紀錄: home visit, environmental observation, family interview, single service event.
- 專家到宅與跨網絡共訪紀錄: medical, long-term-care, social welfare, school, or other professionals join a visit.
- 網絡會議紀錄: multi-agency meeting, coordination, decisions, or role division.
- 升降級評估: original service level, changed risk, changed service density, upgrade/downgrade.
- 結案報告: service goal reached, case transferred, moved out of jurisdiction, refusal with no immediate risk, death, or service closure.
- 個案資料整理草稿: source is too incomplete to classify.

## Default Output

Unless the user requests a different format, respond with:

```markdown
# 正式紀錄草稿

（依判斷出的模板撰寫）

---

# 待補資料與待確認事項

1. ...

---

# 本次整理說明

1. 本次主要依據哪些資料整理。
2. 哪些內容因資料不足未寫成確定判斷。
3. 後續建議補充哪些資料。
```

If the user says "直接正式版" or asks to omit explanation, keep the formal draft and 待補資料 section but omit 本次整理說明.

## References

- `references/01_報告格式規格.md`: full structure and section purpose.
- `references/02_詞彙與論述方式指引.md`: user's wording, phrases, risk language, and conversion examples.
- `references/03_資料欄位對應表.md`: field-to-section mapping.
- `references/04_逐字稿與雜亂資料處理規則.md`: messy transcript and note handling.
- `references/05_報告類型判斷規則.md`: report type classification.
- `references/06_去識別化規則.md`: privacy and anonymization.
- `references/07_禁止推論與品質檢核.md`: no-invention and final quality rules.
- `references/08_AGENT工作流程設計.md`: multi-source agent-style processing.
- `references/templates/`: report templates.
- `references/checklists/`: missing-data and final-quality checks.
- `references/examples/`: style examples for forward use.
