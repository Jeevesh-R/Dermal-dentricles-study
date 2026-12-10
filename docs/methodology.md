# Methodology overview

## Airfoil reference geometry

The working reference is `CAD/airfoil/NACA_WING.step`, interpreted by the geometry scripts as a nominal NACA 0012 wing with X spanwise, +Y upward, and Z chordwise. The script uses the standard NACA 0012 thickness distribution to estimate upper-surface locations. The STEP model and analytical NACA surface must be checked against one another before final placement.

## Denticle representation

The initial feature is the supplied `578_denticle_source.STL`. A simplified derivative is retained separately. The Python scripts use `numpy` for coordinate and rotation operations and `trimesh` for mesh I/O and transformation.

## Array generation

The preview generator defines a 5 × 5 central patch using the spacing intended for a 56 × 20 array, and tests local X and local Y as alternative chordwise axes. The full-array generator defines 56 spanwise × 20 chordwise positions and an upstream-facing orientation. A 56 × 20 layout is 1,120 feature placements. CSV files record preview placement coordinates.

## Preliminary CFD

A separate SolidWorks Flow Simulation run was performed on an isolated denticle. The repository includes a local velocity-contour screenshot and a goal-monitor screenshot. The available screenshots are visual evidence of the setup and solver monitor, not a full-wing aerodynamic comparison.

## Planned controlled comparison

The next defensible step is to create a verified smooth baseline and a verified textured airfoil case. Match the domain, inlet/outlet and wall boundary conditions, fluid properties, reference quantities, solver settings, and convergence checks. Verify the mesh and near-wall resolution, then report integrated lift and drag and calculate clearly defined coefficients at matched conditions. A local contour plot is useful for interpretation but must not replace quantitative force measurements.
