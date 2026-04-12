import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# PARAMETERS (EDIT THESE)
# -----------------------------

property_price = 1_000_000
down_payment = 100_000
mortgage_years = 30

# Interest (Euribor-like variability)
base_interest_annual = 0.0375
interest_volatility_annual = 0.01  # +/- variation per year

# Rent
initial_rent = 1600
rent_growth_annual = 0.02

# Investment
investment_return_annual = 0.10
capital_gains_tax = 0.28

# Property
property_growth_annual = 0.03
maintenance_rate_annual = 0.01
imi_rate_annual = 0.003

# -----------------------------
# DERIVED VALUES
# -----------------------------

months = mortgage_years * 12
loan_amount = property_price - down_payment

monthly_return = investment_return_annual / 12
monthly_property_growth = property_growth_annual / 12
monthly_rent_growth = rent_growth_annual / 12

# -----------------------------
# HELPER FUNCTION
# -----------------------------

def calculate_monthly_payment(principal, monthly_rate, n_months):
    return principal * (monthly_rate * (1 + monthly_rate) ** n_months) / ((1 + monthly_rate) ** n_months - 1)

# -----------------------------
# INITIAL STATE
# -----------------------------

remaining_loan = loan_amount
property_value = property_price
investment_balance = 0

buy_net_worth = []
rent_net_worth = []

current_rent = initial_rent
total_rent_paid = 0

# Initial mortgage setup
current_monthly_rate = base_interest_annual / 12
mortgage_payment = calculate_monthly_payment(loan_amount, current_monthly_rate, months)

# -----------------------------
# SIMULATION LOOP
# -----------------------------

for m in range(months):

    # --- Interest rate changes yearly ---
    if m % 12 == 0 and m > 0:
        yearly_shift = np.random.uniform(-interest_volatility_annual, interest_volatility_annual)
        new_rate_annual = max(0.001, base_interest_annual + yearly_shift)
        current_monthly_rate = new_rate_annual / 12

    # --- BUY SCENARIO ---
    interest_payment = remaining_loan * current_monthly_rate
    principal_payment = mortgage_payment - interest_payment
    remaining_loan -= principal_payment

    # Property appreciation
    property_value *= (1 + monthly_property_growth)

    # Costs
    maintenance = property_value * (maintenance_rate_annual / 12)
    imi = property_value * (imi_rate_annual / 12)

    # Net equity
    buy_equity = property_value - remaining_loan
    buy_net_worth.append(buy_equity)

    # --- RENT + INVEST SCENARIO ---
    investment_balance *= (1 + monthly_return)

    monthly_investment = mortgage_payment - current_rent - maintenance - imi
    if monthly_investment > 0:
        investment_balance += monthly_investment

    total_rent_paid += current_rent
    current_rent *= (1 + monthly_rent_growth)

    # Apply capital gains tax approximation
    taxed_balance = investment_balance * (1 - capital_gains_tax)

    rent_net_worth.append(taxed_balance - total_rent_paid)

# -----------------------------
# RESULTS
# -----------------------------

final_buy = buy_net_worth[-1]
final_rent = rent_net_worth[-1]

print("---- FINAL RESULTS ----")
print(f"Buy Net Worth: €{final_buy:,.0f}")
print(f"Rent + Invest Net Worth: €{final_rent:,.0f}")
print(f"Difference (Rent - Buy): €{final_rent - final_buy:,.0f}")

# -----------------------------
# PLOT GRAPH
# -----------------------------

years = np.arange(months) / 12

plt.figure()
plt.plot(years, buy_net_worth, label="Buy")
plt.plot(years, rent_net_worth, label="Rent + Invest")

plt.xlabel("Years")
plt.ylabel("Net Worth (€)")
plt.title("Buy vs Rent + Invest (Full Model - Lisbon)")
plt.legend()

plt.show()