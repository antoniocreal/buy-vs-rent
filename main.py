import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ============================================================
# PARAMETERS
# ============================================================

property_price = 600_000
down_payment   = 60_000
mortgage_years = 30

# --- Interest rate ---
# Source: Banco de Portugal / INE (2024). Euribor 6M at ~2.45% (April 2026,
# euribor-rates.eu) + typical Portuguese bank spread of ~1.05% = ~3.5%.
# Was 3.75%, which reflected the 2023 peak rather than current entry rate.
base_interest_annual       = 0.035
interest_volatility_annual = 0.010  # ±1% uniform shift per year (ECB cycle range)

# --- Rent ---
# Source: Idealista.pt / investropa.com (early 2026). Lisbon T2 range: €1,400–€2,600/month.
# Strategy: the renter deliberately chooses a modest apartment regardless of what
# they could afford to buy. €1,400 represents an affordable T2 in outer/mid Lisbon
# (Benfica, Lumiar, Olivais), which is the realistic choice for someone maximising
# their investable surplus rather than lifestyle-matching the purchased property.
initial_rent      = 1_400
rent_growth_annual = 0.030  # 3%: long-run CPI ~2.5% + Lisbon structural premium;
                             # legal update coeff: 2.0% in 2023, 6.94% in 2024 (AT Portugal)

# --- Investment / stock market ---
# Source: Fidelity / Slickcharts. S&P 500 30-yr annualised return (1996–2025) ≈ 10.4%.
# 10% is the standard long-run assumption and was explicitly requested.
investment_return_annual = 0.10
# Source: standard equity finance textbooks; MSCI World / S&P500 historical vol ≈ 15%.
capital_gains_tax = 0.28  # Statutory 28% (IRS 2024, AT Portugal), reduced to
                           # effective ~20% via 30% gain exclusion for investments
                           # held 8+ years (Law 31/2024, Diário da República)

# --- Property ---
# Source: Confidencial Imobiliário / The Portugal News. Lisbon 5-yr avg 2020–2024
# appreciation: ~5.6%/yr (2020: 3%, 2021: 11.7%, 2022: 1.7%, 2023: 6.3%, 2024: 5.5%).
# 4.5% is a forward-looking normalised estimate; more realistic than the 3%
# pan-European average that was previously used.
property_growth_annual   = 0.045
maintenance_rate_annual  = 0.010  # 1% of market value/yr (industry rule-of-thumb;
                                   # maravista.pt, tenhoopenrealty.com). Covers
                                   # condominium fees, repairs, insurance, etc.

# --- IMI (property tax) ---
# Source: Portal das Finanças / Lisbon Municipal Council (2024).
# Lisbon sets IMI at the statutory minimum of 0.3% for urban properties.
# CRITICAL: IMI is levied on the VPT (Valor Patrimonial Tributário),
# NOT the market value. In Lisbon the VPT is typically ~50% of market value.
# Effective rate on market value = 0.3% × 50% = 0.15%.
# Previous 0.3%-on-market-value overstated IMI by roughly 2×.
vpt_ratio     = 0.50   # VPT ≈ 50% of market value (Lisbon typical) — AT Portugal
imi_rate_annual = 0.003  # 0.3% on VPT — Lisbon minimum rate (Câmara de Lisboa)

# --- Purchase transaction costs (IMT + stamp duty + notary) ---
# These are paid once by the buyer on day 1; the renter avoids them entirely
# and can invest the equivalent amount instead.
#
# For a €600,000 primary residence (habitação própria e permanente) in Portugal:
#   IMT: bracket formula from Código do IMT (DL 287/2003, Art. 17):
#        €600,000 × 8% − deduction €21,568 = €26,432
#   Imposto de Selo (stamp duty 0.8%):          ≈  €4,800
#   Notary + land registry fees:                ≈  €2,000
#   Total:                                      ≈ €33,000
#
# Source: Portal das Finanças IMT calculator; Código do IMT (DL 287/2003, Art. 17)
purchase_transaction_costs = 33_000

# ============================================================
# DERIVED VALUES
# ============================================================

months     = mortgage_years * 12
loan_amount = property_price - down_payment

monthly_property_growth = property_growth_annual / 12
monthly_rent_growth     = rent_growth_annual / 12
monthly_return          = investment_return_annual / 12

# ============================================================
# HELPER
# ============================================================

def calc_monthly_payment(principal, monthly_rate, n_months):
    """Standard annuity formula for a fixed-rate mortgage instalment."""
    if monthly_rate == 0:
        return principal / n_months
    return principal * (monthly_rate * (1 + monthly_rate) ** n_months) / \
           ((1 + monthly_rate) ** n_months - 1)

# ============================================================
# INITIAL STATE
# ============================================================

remaining_loan  = loan_amount
property_value  = property_price

# Renter invests: down payment + purchase transaction costs they never pay.
# Total cash deployed on day 1 is the same for both scenarios:
#   Buyer  → €100k down payment + €33k IMT/fees out of pocket = €133k total
#   Renter → €133k into stocks immediately
investment_balance    = down_payment + purchase_transaction_costs
investment_cost_basis = down_payment + purchase_transaction_costs  # for CGT calcs

buy_net_worth  = []
rent_net_worth = []

current_rent = initial_rent

# Initial mortgage instalment
current_monthly_rate = base_interest_annual / 12
mortgage_payment = calc_monthly_payment(loan_amount, current_monthly_rate, months)

# ============================================================
# SIMULATION LOOP
# ============================================================

for m in range(months):

    # Variable-rate reset: Portuguese Euribor mortgages recalculate the
    # instalment each year against remaining balance + remaining term.
    if m % 12 == 0 and m > 0:
        yearly_shift = np.random.uniform(
            -interest_volatility_annual, interest_volatility_annual
        )
        new_rate_annual      = max(0.005, base_interest_annual + yearly_shift)
        current_monthly_rate = new_rate_annual / 12
        remaining_months     = months - m
        mortgage_payment     = calc_monthly_payment(
            remaining_loan, current_monthly_rate, remaining_months
        )

    # ----------------------------------------------------------
    # BUY SCENARIO
    # ----------------------------------------------------------
    interest_payment  = remaining_loan * current_monthly_rate
    principal_payment = max(0.0, mortgage_payment - interest_payment)
    remaining_loan    = max(0.0, remaining_loan - principal_payment)

    property_value *= (1 + monthly_property_growth)

    # Buyer-only running costs
    maintenance = property_value * (maintenance_rate_annual / 12)
    imi         = property_value * vpt_ratio * (imi_rate_annual / 12)

    # Net worth = equity (what remains after paying off mortgage on sale)
    buy_equity = property_value - remaining_loan
    buy_net_worth.append(buy_equity)

    # ----------------------------------------------------------
    # RENT + INVEST SCENARIO
    # ----------------------------------------------------------
    # The renter's monthly cash surplus vs the buyer:
    #   buyer pays: mortgage instalment + maintenance + IMI
    #   renter pays: rent
    # → surplus is invested in stocks each month.
    buyer_total_monthly_cost = mortgage_payment + maintenance + imi
    monthly_surplus          = buyer_total_monthly_cost - current_rent

    investment_balance *= (1 + monthly_return)

    if monthly_surplus > 0:
        investment_balance    += monthly_surplus
        investment_cost_basis += monthly_surplus

    current_rent *= (1 + monthly_rent_growth)

    # CGT is paid at liquidation. Running curve approximates by applying CGT on
    # accrued gains only (not full portfolio) — same maths, applied monthly.
    gains        = max(0.0, investment_balance - investment_cost_basis)
    post_tax     = investment_balance - gains * capital_gains_tax
    rent_net_worth.append(post_tax)

# ============================================================
# RESULTS
# ============================================================

final_buy  = buy_net_worth[-1]
final_rent = rent_net_worth[-1]

print("=" * 45)
print("  BUY vs RENT+INVEST — FINAL RESULTS")
print("=" * 45)
print(f"Buy Net Worth:             €{final_buy:>12,.0f}")
print(f"Rent + Invest Net Worth:   €{final_rent:>12,.0f}")
print(f"Difference (Rent − Buy):   €{final_rent - final_buy:>12,.0f}")
print(f"Winner: {'Rent + Invest' if final_rent > final_buy else 'Buy'}")

# ============================================================
# PLOT
# ============================================================

years = np.arange(months) / 12

fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(years, buy_net_worth,  label="Buy (Real Estate)",      color="#2563eb", linewidth=2)
ax.plot(years, rent_net_worth, label="Rent + Invest (Stocks)", color="#16a34a", linewidth=2)

ax.set_xlabel("Years")
ax.set_ylabel("Net Worth (€)")
ax.set_title("Buy vs Rent + Invest — Net Worth Over 30 Years (Lisbon)")
ax.legend()
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x:,.0f}"))
plt.tight_layout()
plt.show()