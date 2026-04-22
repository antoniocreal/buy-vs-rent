# Rent vs. Buy: Financial Simulation (Lisbon Market)

A rigorous, research-backed Python simulation to answer a critical financial question: **Is it better to buy a home in Lisbon, or to rent and invest the difference in the stock market?**

This project provides a complete, side-by-side financial comparison tracking **net worth** over a 30-year period. It avoids common modeling mistakes by using realistic parameters sourced from the Portuguese market (Banco de Portugal, AT Portugal, Idealista, etc.).

---

## Scenario Comparison

The simulation models two symmetric paths for a fixed amount of initial capital:

1.  **Buy Scenario**: Purchase a property using available cash for the down payment and transaction costs (IMT, Stamp Duty, Notary). The remainder is financed via a mortgage. The model tracks property appreciation, mortgage amortization, variable interest rates, maintenance, and property taxes (IMI).
2.  **Rent + Invest Scenario**: Rent a property and invest the *entire* initial capital (what would have been the down payment and purchase costs) into a global stock index fund immediately. Every month, the difference between the buyer's total costs (mortgage + maintenance + IMI) and the rent is invested.

**Cash Flow Symmetry:** Whichever option is cheaper in a given month sees the surplus cash invested, ensuring a perfectly fair theoretical comparison of net worth.

---

## Technical Accuracy & Implementation

Most basic calculators ignore the nuances of the Portuguese market. This model includes:

*   **Upfront Cost Opportunity:** The renter invests the heavy transaction fees (IMT/Stamp Duty) on Day 1, which significantly impacts compounding.
*   **Variable-Rate Amortization:** Recalculates monthly installments annually based on the remaining balance and term at new interest rates, mirroring the Portuguese Euribor model.
*   **IMI on VPT:** Property tax (0.3%) is calculated on the **VPT** (Valor Patrimonial Tributário), not market price. In Lisbon, this effectively halves the tax burden compared to naive models.
*   **Cost Basis Tracking:** Capital Gains Tax (CGT) is applied only to *realized gains* upon liquidation, not total portfolio value.
*   **Volatility Scaling:** In Monte Carlo runs, monthly returns are scaled using $\sigma / \sqrt{12}$ to capture realistic market crashes and bull runs.

---

## Overview of the Models

| File | Purpose |
|------|---------|
| `main.py` | **Deterministic Model**: A single run where property/rent growth is fixed. Only interest rates have randomness. Useful for seeing the "structure" and crossover points. |
| `monte_carlo.py` | **Stochastic Model**: Runs 500+ independent simulations with random monthly draws for stocks and property growth. Produces percentile fan charts and win-rate statistics. |

---

## Configuration & Sourced Parameters

Default values represent a baseline Lisbon scenario, but all parameters are configurable at the top of the script files.

| Parameter | Default Value | Source / Rationale |
|-----------|---------------|-------------------|
| Property Value | €600,000 | Mid-tier Lisbon apartment |
| Down Payment | 10% | Standard minimum for residents in Portugal |
| Mortgage Rate | 3.5% + Vol | Euribor 6M + Bank Spread (Apr 2026 data) |
| Initial Rent | €1,400 | T2 in outer Lisbon (Benfica/Lumiar) |
| Stock Return | 10% (Mean) | S&P 500 30-year annualized historical average |
| Property Growth | 4.5% (Mean) | Lisbon 5-year average (Confidencial Imobiliário) |
| Maintenance | 1% of Value | Industry rule-of-thumb; covers condo fees and repairs |
| Capital Gains Tax | 20% | Effective rate reflecting Law 31/2024 (30% exclusion for 8+ yr holds) |
| Purchase Costs | ~€33,000 | Portuguese IMT, Stamp Duty, and Notary fees for a €600k property |

---

## Getting Started

### Prerequisites

- Python 3.10+ (Tested on 3.13)
- Dependencies: `numpy`, `matplotlib`

### Installation

```bash
pip install numpy matplotlib
# OR if using uv:
uv sync
```

### Usage

1.  **Deterministic Run**  
    ```bash
    uv run python main.py
    ```
2.  **Monte Carlo Probabilistic Run**  
    ```bash
    uv run python monte_carlo.py
    ```

---

## Limitations & Assumptions

- **Lifestyle Assumption**: The default assumes the renter lives in a more modest apartment than the buyer to prioritize investment. For a "like-for-like" quality comparison, increase the `rent_initial` parameter.
- **Leverage**: Property appreciation applies to the full market value, not just equity. This correctly models the primary economic advantage of buying.
- **Selling Costs**: Estate agent commissions (~5%) and property-specific liquidation taxes are factored into the final Net Worth calculation.

---

## License

This project is available under the MIT License.
