# 数据中心投资估算表生成器

开箱工场 · WorkBuddy · 1.0.0

根据用户量价和费用范围生成 Excel 投资估算表及 Markdown 摘要，列出预备费基数、单柜及单位 IT 功率指标，年运营费另列。需本机 Python 和 XlsxWriter。

[下载原版技能 ZIP](https://github.com/xingqi13/dc-investment-workbuddy/releases/download/v1.0.0/openbox-dc-investment-workbuddy-1.0.0.zip) · [版本说明](https://github.com/xingqi13/dc-investment-workbuddy/releases/tag/v1.0.0) · [运行指南](openbox-dc-investment/SKILL.md)

## 在 WorkBuddy 中使用

在本地导入上面的技能 ZIP，保留其单层技能目录。也可以从技能市场搜索「数据中心投资估算表生成器」，上架状态以客户端为准。使用前备好 Python 3.10 或更高版本及相应依赖。

- 按同一含税口径汇总建筑、安装、设备及其他费用，保留每项量价依据。
- 按确认的费率计取预备费，单列建设期利息，指出未确认的费用类别。
- 计算单柜和每千瓦 IT 投资，把每年运维费用单独列出。

## 用示例试跑

在源码根目录打开终端，建议先激活独立的 Python 虚拟环境。以下命令使用随包虚构数据。重复运行时请使用新的输出位置。

~~~shell
python -m pip install -r requirements.txt
python -B -X utf8 openbox-dc-investment/scripts/generate.py openbox-dc-investment/examples/sample.json --out output/demo
~~~

虚构示例合计 458,660 元，其中预备费 17,560 元。年运营费 8,800 元单列，结果包含 Excel 工作簿和 Markdown 摘要。

## 适用范围

只用输入的数量、单价、费用口径和取费条件，不自动询价。估算结果供方案比较，正式报价须另行核定。

请保留原件，只处理有权使用的输入。源码和安装包公开供查阅和下载，权利说明见 [LICENSE](LICENSE)。

## 下载校验

SHA-256 · 86e21f6641e9164ad2264550e8847d60c61635318f7b4e72158a061f8e3d08aa
