# Geometry and asset audit

Audit performed on the supplied files with Python `trimesh`; dimensions are in the STL/STEP coordinate units interpreted as millimetres by the project scripts.

## STL topology: raw triangle soup versus processed mesh

STL stores triangles independently and often repeats vertex coordinates instead of sharing vertex indices. In the raw loaded mesh (`process=False`), this means the topology check reports `is_watertight = False`. After duplicate vertices are merged and the mesh is processed (`process=True`, removal of unreferenced vertices, and validation), the available assets report watertight meshes. This is a mesh-topology result only; it does not prove CAD solid validity, correct placement, or CFD readiness.

| Asset | Faces | Vertices after processing | Watertight after processing |
|---|---:|---:|---|
| Source denticle STL | 600 | 302 | Yes |
| Simplified/repaired denticle STL | 568 | 288 | Yes |
| 5 × 5 preview, local X | 15,000 | 7,550 | Yes |
| 5 × 5 preview, local Y | 15,000 | 7,550 | Yes |
| Full 56 × 20 array | 672,000 | 338,240 | Yes |

## Full-array coordinate mismatch

The generator header and constants describe the wing as:

- span axis X = 0 to 200 mm;
- upper surface in +Y;
- chordwise Z from +122.7747 mm (leading edge) to −131.2756 mm (trailing edge);
- target full-array span centres from X = 6 to 194 mm;
- chordwise stations from 0.08c to 0.90c.

The inspected `denticle_full_56x20_upstream.stl` instead has these bounds:

- X: −100.000 to +100.000 mm;
- Y: approximately 0.412 to 16.684 mm;
- Z: approximately −127.167 to +127.403 mm.

The X extent is centred on zero rather than running from 0 to 200 mm. The Z extent nearly covers the full chord rather than the specified 8%-to-90% interval. The available evidence does not establish the cause; possibilities include an alternate coordinate origin, a transform, or a different export stage. Treat the full-array mesh as an unverified export until it is overlaid with the STEP wing and confirmed in CAD.

## Airfoil geometry

The supplied `NACA WING.step` was measured in the project notes as approximately X = 0 to 200 mm and Z = −131.276 to +122.775 mm, giving a chord of about 254.05 mm. The script assumes a symmetric NACA 0012 thickness distribution. Validate the actual STEP surfaces and coordinate frame directly before using the script's analytical surface function as the placement reference.

## Interpretation limits

A watertight tessellated mesh does not prove that all denticles touch the wing, do not intersect one another, have the intended upstream-facing direction, or create a suitable fluid domain. Those checks remain necessary. The isolated-denticle CFD screenshot is separate from the full-array geometry audit and cannot substitute for a matched airfoil comparison.
