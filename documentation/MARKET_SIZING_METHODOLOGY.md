# Deterministic Market Sizing Methodology (TAM / SAM / SOM)

## 1. TAM (Total Addressable Market)
- **Methodology:** Bottom-Up Unit Economic Aggregation.
- **Formula:**
  $$\text{TAM} = \text{Total Potential Customers} \times \text{Annual Revenue Per Customer (ARPU)}$$
- **Decimal Precision:** All calculations use Python `Decimal` with rounding to two decimal places.

## 2. SAM (Serviceable Available Market)
- **Methodology:** Geographic accessibility and delivery channel reach filtration.
- **Formula:**
  $$\text{SAM} = \text{TAM} \times \text{Geographic Reach \%} \times \text{Channel Reach \%}$$

## 3. SOM (Serviceable Obtainable Market)
- **Methodology:** Realistic market capture potential within Year 1 based on available capital.
- **Formula:**
  $$\text{SOM} = \text{SAM} \times \text{Target Obtainable Market Share \%}$$
