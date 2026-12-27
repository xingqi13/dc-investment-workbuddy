"""Local itemized investment and annual expense register in CNY."""
from decimal import ROUND_HALF_UP
from local_book import Book, D, MISSING, dec, fields, md, num, require, rows, run, txt

CATS = ["建筑", "安装", "设备", "其他", "预备费", "建设期利息", "铺底流动资金", "年运营"]


def money(v):
    return v.quantize(D("0.01"), rounding=ROUND_HALF_UP)


def build(d, title, source):
    fields(d, ["项目", "虚构示例", "依据", "口径", "明细"], ["机柜数", "IT功率kW", "预备费率百分数", "未计说明"])
    basis = d["口径"]
    require(basis in ("含税", "不含税"), "所有行须统一为含税或不含税人民币口径")
    excluded = fields(d.get("未计说明", {}), [], CATS)
    b = Book(title)
    info = f"{basis}人民币元。依据：{source}。按输入范围汇总，年运营费用另列。"
    s = b.sheet("投资汇总", info, ["费用项", "金额或指标", "单位", "口径与待核事项"], [30, 27, 20, 62])
    detail = b.sheet("费用明细", "输入均为人民币元，数量乘单价逐项四舍五入到分。年运营仅填一年费用。",
                     ["类别", "项目", "单位", "数量", "单价（元）", "合价（元）", "量价依据"],
                     [18, 29, 12, 16, 21, 23, 39], 2)
    amounts = {}
    seen = set()
    items = rows(d["明细"], "明细", 1, 500)
    for r, it in enumerate(items, 4):
        fields(it, ["类别", "项目", "单位", "数量", "单价元", "依据"])
        cat = txt(it["类别"], "类别")
        require(cat in CATS, "存在未识别的类别：" + cat)
        name = txt(it["项目"], "项目", 30)
        unit = txt(it["单位"], "单位", 8)
        origin = txt(it["依据"], "依据", 48)
        require((cat, name) not in seen, "同类别同名项目重复，请注明分区或规格")
        seen.add((cat, name))
        qty = num(it["数量"], "数量")
        price = num(it["单价元"], "单价元", zero=True)
        amount = money(qty * price)
        amounts[cat] = amounts.get(cat, D(0)) + amount
        b.put(detail, r, [cat, name, unit, qty, price, (f"=ROUND(D{r}*E{r},2)", amount, "amount"), origin], 74)
    last = len(items)+3
    detail.autofilter(2, 0, last-1, 6)
    require(set(amounts) - {"年运营"}, "至少提供一项投资费用")
    rate = None
    if "预备费率百分数" in d:
        require("预备费" not in amounts, "预备费不可同时输入金额和费率")
        rate = num(d["预备费率百分数"], "预备费率百分数", zero=True, maximum=100)
        require(all(k in amounts or k in excluded for k in CATS[:4]), "费率计取前须明确建筑、安装、设备及其他费用范围")
        amounts["预备费"] = money(sum(amounts.get(k, D(0)) for k in CATS[:4])*rate/100)
    require(not (set(amounts) & set(excluded)), "未计说明与已列项重复")
    require(sum(amounts.values()) < D("1000000000000"), "金额过大，请拆分批次")
    missing = [k for k in CATS[:-1] if k not in amounts and k not in excluded]
    total = sum(amounts.get(k, D(0)) for k in CATS[:-1])
    label = "已列投资小计" if missing else "范围内总投资"
    msg = "待确认：" + "、".join(missing) if missing else "按已确认的范围汇总，未计项见下表。"
    b.put(s, 4, [label, ("=SUM(B6:B12)", total, "amount"), "元", msg])
    b.put(s, 5, ["折合万元", ("=ROUND(B4/10000,4)", money4(total/10000), "result"), "万元", "以元为准。"])
    text = [f"# {md(title)} · 数据中心投资估算表", "", md(info), "",
            f"**{label} {total:,.2f} 元**，折合 {money4(total/10000):,.4f} 万元。{msg}", "",
            "## 分项及范围", "", "| 类别 | 金额（元） | 说明 |", "|---|---:|---|"]
    for r, cat in enumerate(CATS, 6):
        value = amounts.get(cat)
        annual = cat == "年运营"
        if value is None:
            desc = "未计，" + txt(excluded[cat], "未计说明", 60) if cat in excluded else "待补口径与金额"
            cell = "未计" if cat in excluded else MISSING
        elif cat == "预备费" and rate is not None:
            cell = ("=ROUND(SUM(B6:B9)*B14/100,2)", value, "amount")
            desc = "建筑、安装、设备和其他费用之和乘预备费率。"
        else:
            cell = (f"=SUMIF('费用明细'!A4:A{last},A{r},'费用明细'!F4:F{last})", value, "amount")
            desc = "一年费用，单列，不计入投资。" if annual else "按费用明细逐行汇总。"
        b.put(s, r, [cat, cell, "元/年" if annual else "元", desc], 58)
        text.append(f"| {cat} | {value:,.2f} | {md(desc)} |" if value is not None else f"| {cat} | {cell} | {md(desc)} |")
    text.extend(["", "## 计取依据与单位指标", ""])
    if rate is not None:
        b.put(s, 14, ["预备费率", rate, "%", "填百分数，基数见预备费行。"])
        text.append(f"- 预备费率为 {dec(rate)}%，基数为建筑、安装、设备和其他费用之和。")
    else:
        b.put(s, 14, ["预备费率", "未使用", "—", "预备费按列项或范围说明处理。"])
        text.append("- 未按费率另计预备费。")
    for r, key, unit, tag in [(15, "机柜数", "柜", "单柜"), (17, "IT功率kW", "kW", "单位 IT 功率")]:
        if key not in d:
            b.put(s, r, [key, MISSING, unit, "缺少分母，未计算对应指标。"])
            text.append(f"- 未提供{key}，未计算{tag}指标。")
            continue
        den = num(d[key], key, 0 if key == "机柜数" else 4)
        value = money(total/den)
        require(value < D("10000000000000"), "单位指标过大，请核对单位")
        b.put(s, r, [key, den, unit, "用户提供，同一建设范围。"])
        b.put(s, r+1, [tag+"投资", (f'=IF(B{r}>0,ROUND(B4/B{r},2),"待确认")', value, "amount"),
                       "元/"+unit, f"{label}除以{key}。"])
        text.append(f"- 按 {dec(den)} {unit} 计，{tag}投资为 {value:,.2f} 元/{unit}。")
    text.extend(["", "金额按每项数量乘单价，四舍五入到分后汇总。未推算税额、融资条件、费率或市场单价。仅用于前期测算，正式报审前需复核范围和量价依据。", ""])
    return b.finish(), "\n".join(text)


def money4(v):
    return v.quantize(D("0.0001"), rounding=ROUND_HALF_UP)


if __name__ == "__main__":
    run(build, "数据中心投资估算表")
