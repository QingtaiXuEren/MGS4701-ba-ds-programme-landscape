# 编码说明（开始前请读完）

本轮只验证两个字段，共三份表。请只使用自己的表，不要查看另一位编码者的文件。

## 各人的表

- **编码者 A**：`coder_A_blind_152.csv` 编 `test_policy`（全部 152 行）；`overlap_40.csv` 两个字段都编。
- **编码者 B**：`coder_B_blind_152.csv` 编 `prerequisite_status`（全部 152 行）；`overlap_40.csv` 两个字段都编。

先把表另存为 `coder_A_152_completed.csv` / `overlap_A_completed.csv`（B 用对应文件名），不要修改原表。

## 可选值（必须逐字使用）

- `test_policy`：Required; Optional; Not required; Waived-Conditional; Recommended; Not reported
- `prerequisite_status`：Required; Recommended; Not required; Not reported

## 判定规则

1. 只依据 `source_url` 指向的官方页面；打不开或页面没写，记 `Not reported`，**不要推测**。
2. 有条件豁免（例如“非商科背景需先修课程”或“可申请 waiver”）记 `Waived-Conditional`，不要并入 `Not required`。
3. 写着“建议具备统计或编程背景”的记 `Recommended`，不要升级为 `Required`。
4. 每行必须填 `evidence_quote`（原文短句，20 词以内）和 `evidence_url`（证据所在页面）。
5. `coder_confidence` 只填 `High` / `Medium` / `Low`；`coder_id` 填 `A` 或 `B`。
6. 无法判断时填 `Not reported`，并在 `notes` 写明原因，不要自行改规则。

## 时间安排

152 行约 40 分钟；40 行重叠表约 10 分钟。完成后把两份副本放回 `data/validation/`，并报告完成行数与剩余项。
