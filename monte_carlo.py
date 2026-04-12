import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# PARAMETERS
# -----------------------------

property_price = 1_000_000
down_payment = 100_000
mortgage_years = 30

# Base assumptions
base_interest = 0.0375
interest_volatility = 0.01

base_return = 0.10
return_volatility = 0.05

base_property_growth = 0.03
property_volatility = 0.02

rent_initial = 1600
rent_growth = 0.02

maintenance_rate = 0.01
imi_rate = 0.003

capital_gains_tax = 0.28

simulations = 1000

# -----------------------------
# HELPERS
# -----------------------------

def monthly_payment(principal, rate, n):
    return principal * (rate * (1 + rate)**n) / ((1 + rate)**n - 1)

# -----------------------------
# SIMULATION
# -----------------------------

months = mortgage_years * 12
loan_amount = property_price - down_payment

buy_results = []
rent_results = []

for sim in range(simulations):

    remaining_loan = loan_amount
    property_value = property_price
    investment_balance = 0

    current_rent = rent_initial
    total_rent_paid = 0

    # Randomized long-term parameters
    annual_return = np.random.normal(base_return, return_volatility)
    annual_property_growth = np.random.normal(base_property_growth, property_volatility)

    monthly_return = max(-0.99, annual_return) / 12
    monthly_property_growth = annual_property_growth / 12
    monthly_rent_growth = rent_growth / 12

    # Initial mortgage
    current_rate = base_interest / 12
    mortgage_payment = monthly_payment(loan_amount, current_rate, months)

    for m in range(months):

        # Interest variation yearly
        if m % 12 == 0 and m > 0:
            shift = np.random.uniform(-interest_volatility, interest_volatility)
            current_rate = max(0.001, (base_interest + shift) / 12)

        # --- BUY ---
        interest_payment = remaining_loan * current_rate
        principal_payment = mortgage_payment - interest_payment
        remaining_loan -= principal_payment

        property_value *= (1 + monthly_property_growth)

        # --- RENT + INVEST ---
        investment_balance *= (1 + monthly_return)

        maintenance = property_value * (maintenance_rate / 12)
        imi = property_value * (imi_rate / 12)

        monthly_investment = mortgage_payment - current_rent - maintenance - imi
        if monthly_investment > 0:
            investment_balance += monthly_investment

        total_rent_paid += current_rent
        current_rent *= (1 + monthly_rent_growth)

    # Final values
    buy_net = property_value - remaining_loan
    rent_net = investment_balance * (1 - capital_gains_tax) - total_rent_paid

    buy_results.append(buy_net)
    rent_results.append(rent_net)

# -----------------------------
# ANALYSIS
# -----------------------------

buy_results = np.array(buy_results)
rent_results = np.array(rent_results)

buy_wins = np.sum(buy_results > rent_results)
rent_wins = np.sum(rent_results > buy_results)

print("---- MONTE CARLO RESULTS ----")
print(f"Buy wins: {buy_wins/simulations:.1%}")
print(f"Rent wins: {rent_wins/simulations:.1%}")
print(f"Average Buy Net Worth: €{np.mean(buy_results):,.0f}")
print(f"Average Rent Net Worth: €{np.mean(rent_results):,.0f}")

# -----------------------------
# PLOT DISTRIBUTION
# -----------------------------

plt.figure()
plt.hist(buy_results, bins=50, alpha=0.5, label="Buy")
plt.hist(rent_results, bins=50, alpha=0.5, label="Rent + Invest")

plt.xlabel("Final Net Worth (€)")
plt.ylabel("Frequency")
plt.title("Monte Carlo Distribution: Buy vs Rent")
plt.legend()

plt.show()