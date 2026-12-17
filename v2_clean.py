# v2_clean.py —— 能读三种格式的第二版
# 用法：python v2_clean.py tests/实验记录.csv out_a.csv
import csv
import json
import logging
import sys
from pathlib import Path

HERE = Path(__file__).parent


def sniff_encoding(path):
    raw = Path(path).read_bytes()[:8192]
    for enc in ("utf-8-sig", "gbk", "utf-16"):
        try:
            raw.decode(enc)
            return enc
        except UnicodeDecodeError:
            continue
    return "utf-8"


def sniff_delimiter(path, enc):
    head = Path(path).read_text(encoding=enc, errors="replace").splitlines()[0]
    best, best_n = ",", -1
    for d in (",", "\t", ";", "|"):
        n = head.count(d)
        if n > best_n:
            best, best_n = d, n
    return best


def pick(row, names):
    for n in names:
        v = (row.get(n) or "").strip()
        if v:
            return v
    return ""


def main(src, dst):
    cfg = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
    enc = sniff_encoding(src)
    delim = sniff_delimiter(src, enc)
    logging.basicConfig(
        filename=str(HERE / "run.log"), level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8")

    ok, bad = [], []
    with open(src, encoding=enc, newline="") as f:
        reader = csv.DictReader(f, delimiter=delim)
        for i, r in enumerate(reader, start=2):
            sample = pick(r, cfg["columns"]["sample"])
            mw_s = pick(r, cfg["columns"]["mw"])
            conc_s = pick(r, cfg["columns"]["conc"])
            unit = pick(r, cfg["columns"]["unit"]) or cfg["default_unit"]
            try:
                mw = float(mw_s)
                conc = float(conc_s)
            except ValueError:
                bad.append((i, sample, "数值无法解析", mw_s, conc_s))
                continue
            if unit not in cfg["units"]:
                bad.append((i, sample, "未知单位: " + unit, mw_s, conc_s))
                continue
            ok.append((sample, mw, conc * cfg["units"][unit]))

    with open(dst, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["样品", "分子量", "浓度_mmol每L"])
        w.writerows(ok)
    with open(HERE / "errors.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["行号", "样品", "原因", "分子量原值", "浓度原值"])
        w.writerows(bad)

    msg = "读入 %d 行，成功 %d，跳过 %d（%s / 分隔符 %r）" % (
        len(ok) + len(bad), len(ok), len(bad), enc, delim)
    print(msg)
    logging.info("%s -> %s | %s", src, dst, msg)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
