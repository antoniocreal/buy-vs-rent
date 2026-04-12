# Rent vs. Buy Simulation

A Python simulation tool to compare the financial outcomes of buying a property versus renting and investing the difference.

## Overview

This project simulates two long-term financial scenarios:
1. **Buy Scenario**: Purchasing a property with a down payment and a mortgage. It accounts for property appreciation, maintenance costs, property taxes (IMI), and variable interest rates.
2. **Rent + Invest Scenario**: Renting a similar property and investing the difference (compared to mortgage and maintenance costs) into a market portfolio. It accounts for rent growth and capital gains tax on investments.

The simulation results in a net worth comparison over the duration of the mortgage.

## Features

- **Variable Interest Rates**: Simulates annual interest rate shifts (Euribor-like) using a volatility parameter.
- **Property Appreciation**: Models the growth of the property value over time.
- **Rent Growth**: Models annual rent increases.
- **Maintenance & Taxes**: Includes ongoing costs of homeownership like maintenance and IMI.
- **Investment Growth**: Simulates market returns for the renting scenario, including a simplified capital gains tax calculation.
- **Visualization**: Generates a graph using Matplotlib to compare net worth progression.

## Getting Started

### Prerequisites

- Python 3.13+
- Dependencies: `numpy`, `matplotlib`

### Installation

Clone the repository and install the dependencies:

```bash
pip install -r requirements.txt
# Or using a modern Python package manager like uv:
uv sync
```

### Usage

1.  **Configure**: Edit the parameters in `config.py` to match your local market conditions (property prices, rent, interest rates, etc.).
2.  **Run**: Execute the simulation:
    ```bash
    python main.py
    ```
3.  **Analyze**: A graph will appear showing the net worth comparison, and the final results will be printed to the console.

## Configuration

All simulation parameters are located in `config.py`. Key parameters include:

- `PROPERTY_PRICE`: The total price of the property.
- `DOWN_PAYMENT`: Initial cash for the purchase.
- `MORTGAGE_YEARS`: Duration of the loan.
- `BASE_INTEREST_ANNUAL`: Starting annual interest rate.
- `INITIAL_RENT`: Starting monthly rent.
- `INVESTMENT_RETURN_ANNUAL`: Expected annual return on investments.
- `CAPITAL_GAINS_TAX`: Tax rate applied to investment gains.

## License

This project is open-source and available under the MIT License.
