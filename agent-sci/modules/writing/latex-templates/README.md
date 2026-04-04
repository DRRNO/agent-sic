# LaTeX 模板说明

> 各会议官方 LaTeX 模板版权归各会议所有，需用户自行从官方渠道下载。
> 下载后按下方说明放入本目录，即可通过框架使用。

---

## 如何获取官方模板

| 会议/期刊 | 官方下载 |
|----------|---------|
| NeurIPS | https://neurips.cc → Author Instructions → LaTeX Style |
| ICML | https://icml.cc → Author Instructions → Style Files |
| CVPR / ICCV / ECCV | https://cvpr.thecvf.com → Author Guidelines |
| ICLR | https://iclr.cc → Call for Papers（年度更新）|
| AAAI | https://aaai.org → Author Kit |
| ACL / EMNLP / NAACL | https://acl-org.github.io/ACLPUB/ |
| IEEE Transactions | https://www.ieee.org → Author Center → LaTeX Style |
| Overleaf 模板库 | 在 Overleaf 搜索会议名，导出 .zip |

---

## 本地目录组织方式

下载并解压后，按如下结构放置：

```
latex-templates/
├── neurips/
│   ├── main.tex          # 你的论文主文件（从模板修改）
│   ├── neurips_2024.sty
│   └── references.bib
├── icml/
│   ├── main.tex
│   └── icml2024.sty
└── {其他会议}/
```

---

## 使用步骤

1. 从官方网站下载模板压缩包
2. 解压并重命名目录（如 `neurips_2024` → `neurips/`）
3. 将目录放入本 `latex-templates/` 下
4. 开始写作时告诉 Claude："用 NeurIPS 模板"，Claude 会定位到对应目录

---

## 贡献模板

如需添加新模板，请参考 `docs/contributing.md`。
要求：模板来源为官方发布版本，注明年份（如在目录名中加 `_2024`）。
