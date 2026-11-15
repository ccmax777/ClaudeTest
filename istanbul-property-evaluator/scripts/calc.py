#!/usr/bin/env python3
"""Deterministic numbers for an Istanbul buy-to-let listing.

Example:
  python3 calc.py --price-try 4300000 --fx 43.5 --net-m2 60 --gross-m2 75 \
      --rent-try 35000 --aidat-try 1500
"""
import argparse


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--price-try", type=float, required=True, help="asking price in TRY")
    p.add_argument("--fx", type=float, required=True, help="TRY per 1 USD")
    p.add_argument("--net-m2", type=float)
    p.add_argument("--gross-m2", type=float)
    p.add_argument("--rent-try", type=float, help="expected monthly rent in TRY (already discounted from asking)")
    p.add_argument("--aidat-try", type=float, default=0, help="monthly site fee, only used for owner-paid vacancy months")
    p.add_argument("--budget-usd", type=float, default=100000)
    p.add_argument("--buyer-pays-full-tax", action="store_true", help="buyer pays full 4%% tapu harcı (default: 2%% split)")
    p.add_argument("--no-agent", action="store_true", help="direct from owner, no buyer commission")
    p.add_argument("--new-build", action="store_true", help="flag KDV risk")
    p.add_argument("--furnish-usd", type=float, default=0)
    p.add_argument("--mgmt-pct", type=float, default=9, help="property management %% of rent")
    p.add_argument("--vacancy-months", type=float, default=1)
    p.add_argument("--tax-pct", type=float, default=12, help="effective income tax %% of gross rent")
    a = p.parse_args()

    usd = a.price_try / a.fx
    out = []
    out.append(f"价格: {a.price_try:,.0f} TRY ≈ ${usd:,.0f} (汇率 1 USD = {a.fx} TRY)")
    over = (usd / a.budget_usd - 1) * 100
    out.append(f"预算: 上限 ${a.budget_usd:,.0f}，{'超出' if over > 0 else '低于'} {abs(over):.0f}%")
    if a.gross_m2:
        out.append(f"单价(brüt): {a.price_try / a.gross_m2:,.0f} TRY/㎡ ≈ ${usd / a.gross_m2:,.0f}/㎡")
    if a.net_m2:
        out.append(f"单价(net):  {a.price_try / a.net_m2:,.0f} TRY/㎡ ≈ ${usd / a.net_m2:,.0f}/㎡")
    if a.gross_m2 and a.net_m2:
        out.append(f"公摊比例: {(1 - a.net_m2 / a.gross_m2) * 100:.0f}%")

    # one-off transaction costs (USD)
    tax = usd * (0.04 if a.buyer_pays_full_tax else 0.02)
    agent = 0 if a.no_agent else usd * 0.024
    fixed = 150 + 500 + 150 + 1500 + 200 + 500 + 300  # döner, SPK, translator, lawyer, POA, inspection, DASK+utilities
    costs = tax + agent + fixed
    total = usd + costs + a.furnish_usd
    out.append(f"交易成本: ≈ ${costs:,.0f} ({costs / usd * 100:.1f}%)"
               f"  [过户税 ${tax:,.0f} / 中介 ${agent:,.0f} / 其他固定 ${fixed:,.0f}]")
    if a.furnish_usd:
        out.append(f"家具: ${a.furnish_usd:,.0f}")
    out.append(f"总投入: ≈ ${total:,.0f}")
    if a.new_build:
        out.append("⚠ 新房：可能另有 KDV 1–20%（"
                   f"${usd * 0.01:,.0f}–${usd * 0.20:,.0f}），需律师确认能否免税")

    if a.rent_try:
        annual = a.rent_try * 12
        gross = annual / a.price_try * 100
        mgmt = annual * a.mgmt_pct / 100
        vacancy = a.rent_try * a.vacancy_months + a.aidat_try * a.vacancy_months
        tax_amt = annual * a.tax_pct / 100
        other = 800 * a.fx  # ≈$400 DASK/insurance/emlak vergisi + ≈$400 accountant per year
        net_try = annual - mgmt - vacancy - tax_amt - other
        net_on_total = net_try / a.fx / total * 100
        out.append(f"月租: {a.rent_try:,.0f} TRY ≈ ${a.rent_try / a.fx:,.0f}")
        out.append(f"毛租售比(按房价): {gross:.2f}%")
        out.append(f"估算净回报(按总投入, 扣管理{a.mgmt_pct:.0f}%/空置{a.vacancy_months:g}月/税{a.tax_pct:.0f}%/杂费≈$800): {net_on_total:.2f}%")
        if net_try > 0:
            out.append(f"回本年限(净, 不计涨租与汇率): ≈ {total / (net_try / a.fx):.1f} 年")
        if a.aidat_try:
            out.append(f"物业费占月租: {a.aidat_try / a.rent_try * 100:.0f}%")
    print("\n".join(out))


if __name__ == "__main__":
    main()
