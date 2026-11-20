# RuralDoc 转诊证据数据集

这是独立的数据仓库，维护公开医疗语料的采集、转诊证据筛选、中文化、人工复核及后续拟合设计。工作台应用在 [SDLTF/RuralDoc](https://github.com/SDLTF/RuralDoc)。

当前冻结数据为 **v0.3.0**：[下载私有 Release](https://github.com/SDLTF/RuralDoc-Referral-Dataset/releases/tag/v0.3.0)。主集 101,305 条：转院 56,862 条、一般转诊 44,443 条；另保留剔除及搁置档案。本地数据统一存放于 `E:/RuralDocData/referral_dataset`。

**后续拟合的标签以医生给出的建议为依据。** 患者询问作为患者信息，患者转述医生建议另行核实；医疗记录中的转运事实与医生转诊建议分开使用。医生字段还需结合来源性质，知识问答、合成或改写回答独立标记。

- [数据来源、处理与使用示例](docs/referral-dataset/README.md)
- [医生建议作为标签的判定口径](docs/referral-dataset/医生建议判定口径.md)
- [拟合设计](docs/referral-dataset/拟合设计草案.md)
- [迁移记录](docs/referral-dataset/repository_migration.json)

## 仓库内容

`scripts/` 保存初版采集、提取、翻译、打包代码；`scripts/referral_dataset/` 保存重分类、复核页面、处理意见应用及医生来源审核工具。`docs/` 保存来源清单、版本说明与校验结果。

冻结包通过 Release 保存。迁移保持 v0.3.0 和父版本数据包的 SHA256 不变；新的医生证据口径用于构建后续训练集，尚未将候选数据批量认定为临床正确建议。

## 验证与运行

```powershell
python -m pip install -r requirements-test.txt
python -m pytest -q
```

测试仅创建少量临时样本，使用系统临时目录，可在 Windows 与 Linux 运行。在本机测试时可把 `TEMP`、`TMP` 指向 E 盘。真实语料处理仍使用 E 盘目录；采集与翻译依赖单独列在 `requirements-referral-dataset.txt`，CI 不下载真实数据和模型。

```powershell
python scripts/referral_dataset/audit_decision_sources.py --database E:/RuralDocData/referral_dataset/release/v0.3.0/referral_zh.sqlite --output E:/RuralDocData/referral_dataset/development/doctor_evidence_v1/source_audit.json
```

该命令只读扫描主集，记录来源、角色、状态的分布，输出报告，不改变冻结数据。来源许可证分别见 `docs/referral-dataset/source_catalog.json`；仓库拆分不改变上游许可。
