# chem-clean-tool

把实验表格转成干净 CSV 的小工具：自动识别编码与分隔符，做列名映射和单位换算，异常行单独落盘，并留下日志。

## 运行

```bash
python v2_clean.py tests/data_b.csv out.csv
```

只用 Python 标准库（`csv`、`json`、`logging`、`pathlib`），不用装依赖。

Windows 如果 `python` 不可用，试 `py v2_clean.py ...`。

## 输入

一份 CSV 或 TXT 表格，至少包含三列（列名可以有别名，见 `config.json`）：

| 列 | 说明 | 别名示例 |
|---|---|---|
| 样品 | 样品编号或名称 | `sample`、`编号`、`名称` |
| 分子量 | 数值 | `mw`、`mw_mol`、`分子质量` |
| 浓度 | 数值，单位由"单位"列给出 | `conc`、`concentration` |
| 单位 | 可选；缺省按 `mmol/L` | `unit` |

支持 UTF-8（含 BOM）、GBK 编码；支持逗号、制表符、分号、竖线分隔。

`tests/` 下有三个样例，分别对应三种常见的"坑"：

| 文件 | 编码 | 分隔符 | 列名 | 单位 |
|---|---|---|---|---|
| `实验记录.csv` | UTF-8 | 逗号 | 中文 | `mmol/L` |
| `data_b.csv` | UTF-8 | 逗号 | 英文 | `mol·L⁻¹` |
| `data_c.txt` | GBK | 制表符 | 中文，无单位列 | 缺省 `mmol/L` |

## 输出

- `out.csv`：`样品, 分子量, 浓度_mmol每L`（浓度统一换算成 mmol/L）
- `errors.csv`：被跳过的行，含行号、样品、原因、原值
- `run.log`：每次运行的时间、输入输出文件名、读入/成功/跳过行数

`out.csv` 写到命令行第二个参数指定的路径；`errors.csv` 和 `run.log` 固定写在脚本所在目录。

## 支持的浓度单位

`mmol/L`、`mM`、`mol/L`、`M`、`mol·L⁻¹`、`mol/L-1`、`umol/L`、`μmol/L`。

出现表里没有的单位时，该行会被跳过并写进 `errors.csv`，原因写"未知单位：xxx"——不会悄悄换算错。

## 已知限制

- 只处理数值型分子量和浓度；文字型的单位（如"克每摩尔"）尚未支持
- 列名映射只认 `config.json` 里列出的别名，改名需要改配置
- 没有单元测试，只有 `tests/` 下三个手工样例
