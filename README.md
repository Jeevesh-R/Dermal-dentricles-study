# Shark Dermal Denticle-Inspired Aerodynamics

**Project type:** Independent CAD and computational-fluid-dynamics (CFD) research  
**Researcher:** Jeevesh Renugopal  
**Status:** Ongoing — preliminary geometry development and isolated-feature CFD only

This repository documents an investigation into translating shark dermal denticle-inspired surface geometry into a repeatable CAD and CFD workflow for a nominal NACA 0012 wing.

> **Research-status note:** This repository does not claim that the current denticle array reduces drag or increases lift. A controlled smooth-wing versus denticle-array comparison has not yet been completed. The exported 56 × 20 array also requires coordinate registration against the STEP airfoil before it can be treated as a verified wing-mounted model.

## Start here

- [Read the preliminary research paper (PDF)](paper/Preliminary_Research_Progress_Paper_Draft.pdf)
- [Read the project status and validation notes](docs/project-status.md)
- [Read the geometry-file audit](docs/asset-audit.md)
- [Read the methodology overview](docs/methodology.md)
- [Read the literature references](references/REFERENCES.md)
- [Browse the GitHub Pages site](https://Jeevesh-R.github.io/Dermal-dentricles-study/) *(enable Pages after making the repository public; URL is a planned destination)*

## Research question

How do the geometry, orientation, and spatial arrangement of shark dermal denticle-inspired features affect airflow over the upper surface of a NACA 0012 airfoil?

## Work completed so far

1. Inspected and prepared a single denticle STL and a simplified/repaired derivative.
2. Developed Python geometry-generation scripts using NumPy and trimesh.
3. Generated two 5 × 5 orientation-preview arrays, testing alternative local STL axes.
4. Exported a 56 × 20 target array (1,120 denticle copies) in an upstream-oriented configuration.
5. Prepared and inspected a nominal NACA 0012 wing STEP model.
6. Ran a preliminary SolidWorks Flow Simulation calculation on an isolated denticle and saved a velocity contour and solver goal-monitor screenshots.

## Important current findings

- The full-array STL contains 672,000 triangular faces, consistent with 1,120 copies of a 600-face source denticle.
- The full-array STL's bounding box is centred at X = -100 to +100 mm, while the STEP wing and full-array script define the span axis as X = 0 to 200 mm. Its chordwise range also differs from the script's intended 8%-to-90%-chord placement interval. This coordinate mismatch must be resolved before using the full-array file in a wing CFD comparison.
- A mesh audit that merges duplicate STL vertex coordinates reports the source, preview, simplified, and full-array meshes as watertight. The unprocessed STL triangle soup does not share vertex indices, so `is_watertight` is false before vertex processing. This distinction supersedes the earlier preliminary PDF wording; see [asset audit](docs/asset-audit.md).
- The isolated-denticle simulation monitor reports four goals achieved at iteration 40 and a solver finish at iteration 42. The averaged X-direction force goal is approximately −1.11945 × 10⁻⁴ N. This is not the drag of the full wing and is not evidence of a drag reduction.

## Repository map

```text
CAD/                 Source denticle and NACA 0012 STEP geometry
code/                Python denticle-array generation scripts
data/placement-csv/  Placement coordinates exported with preview assets
docs/                Project status, methodology, validation, and website
figures/             Manuscript figures and original screenshots
geometry/            5 × 5 previews and the 56 × 20 STL export
paper/               Preliminary paper PDF
references/          Bibliographic references and DOI links
metadata/            File manifest and checksums
```

## Reproducibility and validation

The scripts document assumed axes and dimensions in their headers. Before re-running or extending them, confirm the STEP model coordinate system, units, denticle mounting-face reference, and local flow axis. The exported full-array STL should be overlaid with the airfoil STEP and checked feature by feature. A successful mesh import or watertightness check alone does not establish that the array is aligned, attached, non-intersecting, or ready for CFD.

For a defensible aerodynamic comparison, the smooth and textured cases must use matched boundary conditions, flow domain, reference quantities, solver settings, and mesh-verification criteria. Report integrated lift and drag forces and clearly defined coefficients; do not infer aerodynamic benefit from a local velocity contour alone.

## File and redistribution notes

The repository intentionally has no open-source software license yet. Do not assume that third-party material or CAD assets may be reused outside the permissions attached to their original sources. The two literature papers are cited by DOI rather than re-hosted here. Generated and source CAD/STL assets are included for project documentation; confirm any third-party source-model licensing before public redistribution.

## Acknowledgment and authorship

The underlying research direction, CAD work, geometry-generation work, and simulation work are the researcher's work as represented in the supplied project records. AI assistance was used to help organise the repository and edit explanatory documentation. Git commit attribution should reflect the person who actually creates and commits each change; see `CONTRIBUTING.md` for the one-person initial-push workflow.
