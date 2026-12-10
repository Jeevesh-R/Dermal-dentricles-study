# Project status — 10 December 2026

## Completed or evidenced

- Source single-denticle STL available (600 triangular faces).
- Simplified/repaired denticle derivative available (568 triangular faces).
- Python preview and full-array generation scripts available.
- Two 5 × 5 orientation previews available, each containing 25 copies of the 600-face source mesh.
- A 56 × 20 target export is available, with 1,120 copies represented by 672,000 triangular faces.
- NACA WING STEP geometry available; inspected nominal span is 200 mm and chord is approximately 254.05 mm.
- A separate isolated-denticle SolidWorks Flow Simulation run has saved velocity-contour and goal-monitor screenshots.

## Preliminary isolated-feature solver record

The saved goal monitor shows four goal rows marked `Achieved (IT=40)` and a solver status of 42 iterations. The average X-direction force goal is approximately −1.11945 × 10⁻⁴ N. The associated screenshot should be checked against the original SolidWorks project before treating all goal definitions and boundary conditions as publication-ready. Project notes record a nominal inlet of 10 m/s, but this value is not visible in the goal-monitor screenshot itself.

## Not yet established

- Correct registration of the full 56 × 20 STL on the NACA WING STEP model.
- A valid assembled wing-plus-denticle geometry for the intended CFD workflow.
- Matched smooth-wing and denticle-array simulations.
- Integrated wing lift and drag forces or lift/drag coefficients.
- Mesh-independence, sensitivity to angle of attack, and uncertainty analysis.
- Any measured drag reduction, lift improvement, or performance advantage.

## Immediate next work

1. Reconcile the full-array STL coordinate frame with the STEP wing and script assumptions.
2. Inspect denticle bases, feature-to-feature intersections, feature-to-wing contact, scale, and orientation in CAD.
3. Prepare the smooth control and textured configuration in the same CFD domain.
4. Run matched test cases, verify convergence and mesh sensitivity, and calculate lift and drag coefficients.
5. Update this status and the manuscript only when the corresponding evidence exists.
