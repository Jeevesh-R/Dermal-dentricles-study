# Manuscript update: STL watertightness clarification

The preliminary PDF draft included a statement that the supplied STL files were not watertight. A follow-up check clarifies that this depends on whether duplicate STL vertex coordinates are merged before testing.

- With raw STL triangle soup loaded without processing, vertices are not shared by index and `trimesh.is_watertight` returns `False`.
- After loading with processing enabled, removing unreferenced vertices, and validating the mesh, the currently supplied source denticle, simplified denticle, preview arrays, and full 56 × 20 array all return `True` for `is_watertight`.

This does not resolve the separate coordinate-frame mismatch in the full-array STL. The file should still be treated as unverified on the airfoil until its position, orientation, contact, intersections, and CAD/CFD suitability are checked.

This update supersedes the earlier PDF wording about the mesh watertightness result. The PDF remains labelled a preliminary working draft and should be revised before any formal submission.
