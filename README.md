# Rent vs. Buy: Financial Simulation (Lisbon Market)

This is a comprehensive Python simulation tool designed to answer a common financial question: **Is it better to buy a home, or to rent and invest the difference in the stock market?**

This project was built to test a specific use-case based on realistic parameters for the Lisbon market, taking into account home appreciation, real rent prices, and investment growth over time. 

## Objective
The main goal of this simulation is to provide a complete, side-by-side financial comparison tracking the *net worth* over a 30-year period (typical mortgage duration) rather than just looking at final numbers.

It models two scenarios symmetrically:
1. **Buy Scenario**: Purchasing a property using available cash (split between the down payment and standard purchase costs/taxes). The remaining value is financed through a mortgage. It tracks property appreciation, mortgage amortization, variable interest rates, maintenance, and property taxes (IMI).
2. **Rent + Invest Scenario**: Renting a property and investing the available cash (the avoided down payment and purchase transaction costs) into the stock market. It assumes compounding market returns and factors in monthly investments, rent inflation, and capital gains tax.

*(Note: The default parameters in the scripts represent a baseline Lisbon use-case: a €600,000 property, 10% down payment, €1,400 monthly rent, and 10% annual stock market returns. You can configure all of these to fit your own scenario.)*

Crucially, the code ensures cash flow symmetry. Whichever option is cheaper in a given month sees the surplus cash invested, giving a perfectly fair theoretical comparison. It ultimately calculates the liquidation value ("if you sold everything and paid taxes today") to plot net worth curves over time.

## Overview of the Implementation

The simulation provides two modeling approaches out-of-the-box:

- `main.py`: A **deterministic model** where market conditions follow fixed annual growth rates, but interest rates experience semi-random uniform shifts (to model ECB cycles).
- `monte_carlo.py`: A stochastic **Monte Carlo simulation**. This script models property appreciation and stock market returns as random variables with estimated historical volatilities (drawing normal distributions monthly) over 500 simulations to show median paths and percentile bands, mapping out the probabilistic risk and reward of both scenarios.

### Key Factors Considered
- **Symmetric Surplus Investing:** Both scenarios deploy the exact same capital on day 1 and every month thereafter. 
- **Purchase Costs (IMT, Stamp Duty, Notary):** Buyers pay heavy transaction fees on day 1, which the renter invests right away.
- **Selling Costs & Liquidation Taxes:** For property, agent commissions (5%) and potential Capital Gains Tax are baked into the net worth check. For the renting scenario, 28% stock capital gains tax is accounted for.
- **Taxes (IMI):** Calculated locally (Lisbon minimum 0.3% rate) scaled against the VPT (Valor Patrimonial Tributário) – dynamically tracked.
- **Property Maintenance:** Annual baseline for upkeep or condominium fees. 
- **Inflation & Growth:** Sensible parameters for both property value growth (Lisbon historical averages) and rent inflation.

## Getting Started

### Prerequisites

- Python 3.10+
- Dependencies: `numpy`, `matplotlib`

### Installation

Clone the repository and install the dependencies:

```bash
pip install numpy matplotlib
```
*(Or use a modern Python tool like `uv sync` if applicable)*

### Usage

1. **Deterministic Run**  
   To see a single scenario run tracking standard parameter assumptions with a plotted comparison curve:
   ```bash
   python main.py
   ```

2. **Monte Carlo Probabilistic Run**  
   To run 500 stochastic simulations and map out the confidence intervals for both scenarios:
   ```bash
   python monte_carlo.py
   ```

Both scripts will display a Matplotlib line chart tracking Net Worth visually over 30 years and print out the summary—and the "Winner"—into your console.

## Configuration Parameters
You can adjust the parameters directly at the top of either file (`main.py` or `monte_carlo.py`) to see how outcomes change. They currently default to the Lisbon market:
- Property Value: `€600,000`
- Cash down payment: `€60,000` (10%)
- Initial Monthly Rent: `€1,400`
- Mortgage Duration: `30 Years`
- Base Interest: `3.3% + 1.0% volatility`
- Investment Return: `10% annual`
- Property Growth: `4.5% to 5.5% annual`
- Rent Growth: `3% annual`

## License

This project is available under the MIT License.
