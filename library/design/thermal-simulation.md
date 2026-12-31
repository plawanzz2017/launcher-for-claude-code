---
name: thermal-simulation
group: engineering-cad-simulation
description: "Model conduction, convection and radiation to predict temperatures and heat flow, steady or transient. Pick it for heat sinks, enclosures, electronics cooling or thermal-load checks."
keywords_th: ["จำลองความร้อน", "คำนวณอุณหภูมิชิ้นงาน", "ออกแบบ heat sink", "ระบายความร้อนอุปกรณ์อิเล็กทรอนิกส์", "ค่า thermal resistance", "การนำความร้อน", "transient อุณหภูมิ"]
keywords_en: ["heat transfer", "thermal resistance network", "biot number", "convection coefficient", "junction temperature", "transient thermal", "radiation view factor"]
related: ["cfd-simulation", "finite-element-analysis", "stress-analysis", "engineering-validation"]
---
# thermal-simulation

## When to use
- Predicting the steady-state temperature of a component, PCB or enclosure under a given power dissipation.
- Sizing a heat sink or checking that a junction stays below its rated limit.
- Running a transient heat-up or cool-down study of a part with thermal mass.

## When NOT to use
- Flow-dominated cases that need a resolved velocity field: use `cfd-simulation`.
- Thermal stress or deformation as the main result: use `stress-analysis`.

## Procedure
1. Define the heat sources (W), ambient temperature, duty cycle and the limit temperatures from datasheets.
2. Collect the material k, ρ and cp, including contact resistances and interface materials, with sources.
3. Estimate the dominant mode by hand: conduction R = L/(kA), convection R = 1/(hA), radiation with emissivity ε. Build a resistance network for a first estimate.
4. Compute the Biot number Bi = hL/k. If Bi < 0.1, a lumped model is acceptable, and the time constant is τ = ρVcp/(hA).
5. Choose the model: a 1D network, a 3D conduction FEA, or conjugate heat transfer when h cannot be assumed.
6. Set the boundary conditions (fixed T, heat flux, h with T∞, radiation) and the initial condition for transient runs. Choose a time step that resolves τ.
7. Compare the solved result with the hand network, and run a mesh check at thin layers and interfaces.

## Output
- A temperature map or table at the critical points.
- Heat balance, margin to limits and the assumption list for h and ε.

## Verify
- The heat in equals the heat out to the ambient within a small tolerance.
- The result is within the expected scatter of the hand-calculated network.
- Changing h by its uncertainty range does not flip a pass/fail conclusion.
