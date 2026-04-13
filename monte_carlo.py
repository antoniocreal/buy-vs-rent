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
# Was 3.75%, which reflected the 2023 peak rather than today's entry rate.
base_interest       = 0.033
interest_volatility = 0.010  # ±1% uniform shift/yr (captures ECB easing/tightening cycles)

# --- Stock market ---
# Source: Fidelity / Slickcharts. S&P 500 30-yr annualised return (1996–2025) ≈ 10.4%.
# 10% is the standard long-run assumption and was explicitly requested by the user.
stock_return_mean = 0.10
# Source: Standard equity finance literature; MSCI World / S&P 500 realised vol ≈ 15%.
stock_volatility  = 0.15

# --- Property ---
# Source: Confidencial Imobiliário / The Portugal News. Lisbon 5-yr avg 2020–2024:
# 2020: +3.0%, 2021: +11.7%, 2022: +1.7%, 2023: +6.3%, 2024: +5.5% → avg ~5.6%.
# 4.5% is a forward-looking normalised estimate; more realistic than the 3%
# pan-European figure previously used.
property_growth_mean = 0.055
# 5% annualised vol fits Lisbon historical price swings (e.g. 2021's +11.7%)
property_volatility  = 0.05

# --- Rent ---
# Source: Idealista.pt / investropa.com (early 2026). Lisbon T2 range: €1,400–€2,600/month.
# Strategy: the renter deliberately chooses a modest apartment regardless of what
# they could afford to buy. €1,400 represents an affordable T2 in outer/mid Lisbon
# (Benfica, Lumiar, Olivais), maximising the investable surplus vs the buyer.
rent_initial = 1_400
# Source: AT Portugal / legal rent update coefficient.
# Long-run: ~2.5% CPI trend + Lisbon structural premium.
# Legal update coeff: 2.0% in 2023, 6.94% in 2024 (Portaria 232/2023).
# 3% is a reasonable long-run forward estimate.
rent_growth = 0.030

# --- Costs ---
# Source: maravista.pt / tenhoopenrealty.com. 1% of market value/yr is the standard
# rule-of-thumb for high-end Portuguese properties (covers condominium fees,
# periodic repairs, insurance, AC servicing, painting).
maintenance_rate = 0.010

# --- IMI (Imposto Municipal sobre Imóveis) ---
# Source: Portal das Finanças / Câmara Municipal de Lisboa (2024).
# Lisbon sets IMI at the statutory minimum of 0.3% for urban properties.
# CRITICAL: IMI is levied on VPT (Valor Patrimonial Tributário), NOT market value.
# In Lisbon, VPT ≈ 50% of market value → effective rate on market = 0.3% × 50% = 0.15%.
# Previous code used 0.3% on market value, overstating IMI by ~2×.
vpt_ratio    = 0.50   # VPT ≈ 50% of market value in Lisbon (AT Portugal guidance)
imi_rate     = 0.003  # 0.3% on VPT (Lisbon minimum — Câmara de Lisboa)

# --- Capital gains tax ---
# Source: AT Portugal / Autoridade Tributária e Aduaneira.
# Statutory flat rate: 28% (IRS Código, Article 72).
# Law 31/2024 (Diário da República): 30% of gains excluded for securities held 8+ years
# → effective rate for a 30-yr hold ≈ 19.6%. Using statutory 28% as conservative baseline.
capital_gains_tax = 0.28

# --- Purchase transaction costs (buyer only, day 1) ---
# Source: Código do IMT (DL 287/2003, Art. 17) / Portal das Finanças IMT calculator.
# For a €600,000 primary residence (habitação própria e permanente) in Portugal:
#   IMT:    €600,000 × 8% − deduction €21,568 = €26,432
#   Stamp duty on price (0.8%):              ≈  €4,800
#   Notary + land registry:                  ≈  €2,000
#   Stamp duty on loan (0.6% of loan):       ≈  €3,240
#   Total:                                   ≈ €36,240
# The renter avoids all of this and can invest the equivalent amount instead.
purchase_transaction_costs = (0.08 * property_price - 21_568
                              + 0.008 * property_price
                              + 2_000
                              + 0.006 * (property_price - down_payment))

# --- Property selling costs ---
# Applied to buyer equity at every timestep (honest "if you sold today" view).
# Agent commission: ~5% of sale price (AMI regulated, Decreto-Lei 228/2012).
# IVA 23% on commission adds ~1.15% → total ~6.15%. Using 5% (IVA-exclusive).
#
# Property CGT (Art. 10 CIRS): default 0.0 (reinvestment exemption for primary
# residence). Set to ~0.14 (50% of gains × 28%) for a non-reinvestment exit.
property_selling_fee_rate = 0.05
property_cgt_effective    = 0.00

# --- Simulation settings ---
simulations = 500  # sufficient for stable percentile bands; manageable for time-series

# ============================================================
# DERIVED VALUES
# ============================================================

months      = mortgage_years * 12
loan_amount = property_price - down_payment

def calc_payment(principal, monthly_rate, n_months):
    """Standard annuity formula for a fixed-rate mortgage instalment."""
    if monthly_rate == 0:
        return principal / n_months
    return principal * (monthly_rate * (1 + monthly_rate) ** n_months) / \
           ((1 + monthly_rate) ** n_months - 1)

# ============================================================
# SIMULATION — time-series (simulations × months arrays)
# ============================================================

buy_paths  = np.zeros((simulations, months))
rent_paths = np.zeros((simulations, months))

for sim in range(simulations):

    # --- State ---
    remaining_loan = loan_amount
    property_value = float(property_price)

    # Renter invests: down payment + all transaction costs they never pay.
    # Equalises day-1 cash deployed:
    #   Buyer  → €60k down + ~€36k transaction costs = ~€96k out of pocket
    #   Renter → ~€96k into the stock index immediately
    stock_portfolio       = float(down_payment + purchase_transaction_costs)
    investment_cost_basis = float(down_payment + purchase_transaction_costs)

    # Buyer's surplus investment portfolio (funded in later years when
    # rent grows past the buyer's monthly costs — symmetric with renter).
    buyer_invest_balance    = 0.0
    buyer_invest_cost_basis = 0.0

    current_rent = float(rent_initial)

    current_monthly_rate = base_interest / 12
    mortgage_payment     = calc_payment(loan_amount, current_monthly_rate, months)

    for m in range(months):

        # ----------------------------------------------------------
        # Stochastic draws — monthly granularity (not one draw for
        # 30 years). Annualised vol → monthly vol via /√12.
        # Drawing each month ensures realistic path variance, which
        # is the whole point of a Monte Carlo simulation.
        # ----------------------------------------------------------
        monthly_stock_r = np.random.normal(
            stock_return_mean / 12,
            stock_volatility / np.sqrt(12)
        )
        monthly_prop_r = np.random.normal(
            property_growth_mean / 12,
            property_volatility / np.sqrt(12)
        )

        # Variable-rate mortgage reset each year (Portuguese Euribor standard)
        if m % 12 == 0 and m > 0:
            shift            = np.random.uniform(-interest_volatility, interest_volatility)
            new_annual_rate  = max(0.005, base_interest + shift)
            current_monthly_rate = new_annual_rate / 12
            remaining_months = months - m
            mortgage_payment = calc_payment(
                remaining_loan, current_monthly_rate, remaining_months
            )

        # ----------------------------------------------------------
        # BUY SCENARIO
        # ----------------------------------------------------------
        interest_payment  = remaining_loan * current_monthly_rate
        principal_payment = max(0.0, mortgage_payment - interest_payment)
        remaining_loan    = max(0.0, remaining_loan - principal_payment)

        property_value *= (1 + monthly_prop_r)

        maintenance = property_value * (maintenance_rate / 12)
        imi         = property_value * vpt_ratio * (imi_rate / 12)

        buy_equity = property_value - remaining_loan
        buy_paths[sim, m] = buy_equity

        # ----------------------------------------------------------
        # RENT + INVEST SCENARIO
        # surplus = (mortgage + maintenance + IMI) − rent
        # Maintenance and IMI are buyer-only costs; the renter saves
        # that money and invests it.
        # ----------------------------------------------------------
        buyer_total_cost = mortgage_payment + maintenance + imi

        # Cash flow direction:
        #   monthly_surplus > 0 → buyer costs > rent → renter invests surplus
        #   monthly_surplus < 0 → rent > buyer costs → buyer invests surplus
        monthly_surplus = buyer_total_cost - current_rent

        # Renter portfolio
        stock_portfolio *= (1 + monthly_stock_r)
        if monthly_surplus > 0:
            stock_portfolio       += monthly_surplus
            investment_cost_basis += monthly_surplus

        # Buyer surplus portfolio (late years)
        buyer_invest_balance *= (1 + monthly_stock_r)  # same market exposure
        if monthly_surplus < 0:
            buyer_surplus            = -monthly_surplus
            buyer_invest_balance    += buyer_surplus
            buyer_invest_cost_basis += buyer_surplus

        current_rent *= (1 + rent_growth / 12)

        # ------ Buyer net worth (liquidation view) ------
        property_gain      = property_value - property_price
        property_cgt_cost  = max(0.0, property_gain) * property_cgt_effective
        net_sale_proceeds  = property_value * (1 - property_selling_fee_rate) - remaining_loan - property_cgt_cost

        buyer_gains       = max(0.0, buyer_invest_balance - buyer_invest_cost_basis)
        buyer_invest_net  = buyer_invest_balance - buyer_gains * capital_gains_tax
        buy_paths[sim, m] = net_sale_proceeds + buyer_invest_net

        # ------ Renter net worth (liquidation view) ------
        # CGT approximated on accrued gains as-if liquidated this month
        gains    = max(0.0, stock_portfolio - investment_cost_basis)
        post_tax = stock_portfolio - gains * capital_gains_tax
        rent_paths[sim, m] = post_tax

# ============================================================
# PERCENTILE BANDS
# ============================================================

pct_levels = [10, 25, 50, 75, 90]
years      = np.arange(months) / 12

buy_pcts  = np.percentile(buy_paths,  pct_levels, axis=0)
rent_pcts = np.percentile(rent_paths, pct_levels, axis=0)

# ============================================================
# PLOT 1 — Both medians + bands on one chart
# ============================================================

fig2, ax2 = plt.subplots(figsize=(11, 6))

ax2.fill_between(years, buy_pcts[0], buy_pcts[4], alpha=0.12, color="#2563eb")
ax2.fill_between(years, buy_pcts[1], buy_pcts[3], alpha=0.25, color="#2563eb")
ax2.plot(years, buy_pcts[2], color="#2563eb", linewidth=2.5, label="Buy — Median")

ax2.fill_between(years, rent_pcts[0], rent_pcts[4], alpha=0.12, color="#16a34a")
ax2.fill_between(years, rent_pcts[1], rent_pcts[3], alpha=0.25, color="#16a34a")
ax2.plot(years, rent_pcts[2], color="#16a34a", linewidth=2.5, label="Rent + Invest — Median")

ax2.set_xlabel("Years")
ax2.set_ylabel("Net Worth (€)")
ax2.set_title("Buy vs Rent + Invest — Median + Uncertainty Bands (Lisbon)")
ax2.legend()
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x:,.0f}"))
plt.tight_layout()
plt.show()

# ============================================================
# PLOT 2 — Final-value distribution histogram
# ============================================================

# buy_final  = buy_paths[:,  -1]
# rent_final = rent_paths[:, -1]

# buy_clip  = np.percentile(buy_final,  99)
# rent_clip = np.percentile(rent_final, 99)

# fig3, ax3 = plt.subplots(figsize=(10, 5))
# ax3.hist(buy_final[buy_final   <= buy_clip],  bins=50, alpha=0.55,
#          color="#2563eb", label="Buy")
# ax3.hist(rent_final[rent_final <= rent_clip], bins=50, alpha=0.55,
#          color="#16a34a", label="Rent + Invest")
# ax3.axvline(np.median(buy_final),  color="#2563eb", linestyle="--", linewidth=1.8,
#             label=f"Buy median  €{np.median(buy_final):,.0f}")
# ax3.axvline(np.median(rent_final), color="#16a34a", linestyle="--", linewidth=1.8,
#             label=f"Rent median €{np.median(rent_final):,.0f}")
# ax3.set_xlabel("Final Net Worth (€)")
# ax3.set_ylabel("Frequency")
# ax3.set_title("Distribution of Final Net Worth After 30 Years (Lisbon)")
# ax3.legend()
# ax3.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x:,.0f}"))
# plt.tight_layout()
# plt.show()

# ============================================================
# SUMMARY
# ============================================================

buy_final_vals  = buy_paths[:,  -1]
rent_final_vals = rent_paths[:, -1]
buy_wins = np.sum(buy_final_vals > rent_final_vals)

print(f"\n{'='*50}")
print(f"  MONTE CARLO SUMMARY — {simulations} simulations")
print(f"{'='*50}")
print(f"Buy wins:           {buy_wins / simulations:.1%}")
print(f"Rent + Invest wins: {(simulations - buy_wins) / simulations:.1%}")
print()
print(f"Buy   — Median: €{np.median(buy_final_vals):>12,.0f}  |  Mean: €{np.mean(buy_final_vals):>12,.0f}")
print(f"Rent  — Median: €{np.median(rent_final_vals):>12,.0f}  |  Mean: €{np.mean(rent_final_vals):>12,.0f}")
print()
print(f"Median advantage (Rent − Buy): €{np.median(rent_final_vals - buy_final_vals):>12,.0f}")