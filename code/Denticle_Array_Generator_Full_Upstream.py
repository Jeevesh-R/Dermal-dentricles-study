"""Generate a 56 x 20 shark-denticle array on the upper surface of the uploaded NACA 0012 wing.

Inputs (place in the same folder as this script):
    578 denticle.STL

The uploaded wing STEP was inspected and its coordinate system was measured as:
    X = span, 0 to 200 mm
    Y = airfoil thickness direction; upper surface is +Y
    Z = chord; leading edge +122.7746569 mm, trailing edge -131.2755614 mm

The wing surface is modelled with the NACA 0012 thickness equation. This is appropriate
only if the STEP wing is indeed the intended NACA 0012 geometry. Compare the exported
preview against the original STEP in CAD before using it for CFD.

This script exports denticles only, in the wing's global coordinate system. It does NOT
Boolean-union them to the wing and it does NOT create CFD-ready volume geometry.
"""

from pathlib import Path
import csv
import sys

import numpy as np
import trimesh


# -----------------------------------------------------------------------------
# FILES
# -----------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
DENTICLE_FILE = HERE / "578 denticle.STL"
OUTPUT_DIR = HERE / "denticle_array_output"


# -----------------------------------------------------------------------------
# UPLOADED WING COORDINATES (millimetres; measured from NACA WING.step)
# -----------------------------------------------------------------------------
SPAN_X_MIN = 0.0
SPAN_X_MAX = 200.0
LEADING_EDGE_Z = 122.774656945838
TRAILING_EDGE_Z = -131.275561509093
CHORD_MM = LEADING_EDGE_Z - TRAILING_EDGE_Z
NACA_THICKNESS_RATIO = 0.12


# -----------------------------------------------------------------------------
# ARRAY SETTINGS
# -----------------------------------------------------------------------------
# The intended full layout. The first run makes only a 5 x 5 local preview using
# the same centre-to-centre pitch that the eventual 56 x 20 pattern will use.
FULL_SPAN_COUNT = 56
FULL_CHORD_COUNT = 20

MAKE_FULL_ARRAY = True        # Generate the full 56 x 20 array.
PREVIEW_SPAN_COUNT = 5
PREVIEW_CHORD_COUNT = 5

SPAN_MARGIN_FRACTION = 0.03   # Keep denticles away from the wing tips.
CHORD_START_FRACTION = 0.08   # 0 = leading edge; 1 = trailing edge.
CHORD_END_FRACTION = 0.90

BASE_OFFSET_MM = 0.0          # Raise slightly (e.g. 0.02) only if preview shows interference.


# -----------------------------------------------------------------------------
# DENTICLE ORIENTATION
# -----------------------------------------------------------------------------
# Current STL orientation assumption: local +Z is outward from the flat base.
# The script makes TWO preview files because we have not established which STL
# footprint axis should point downstream. In both files, the selected local axis
# points from the wing leading edge toward its trailing edge (global -Z direction).
LOCAL_BASE_NORMAL = np.array([0.0, 0.0, 1.0])
LOCAL_FLOW_AXES_TO_TEST = ("X",)
FLOW_DIRECTION = "upstream"  # "upstream" points toward the leading edge.

# The reference point is the centre of the STL XY bounding box at its minimum Z.
# If the actual flat mounting face is not parallel to local XY, this must be changed.
USE_AUTO_BASE_REFERENCE = True
CUSTOM_BASE_POINT = np.array([0.0, 0.0, 0.0])  # Used only if USE_AUTO_BASE_REFERENCE=False.


# -----------------------------------------------------------------------------
# NACA 0012 upper-surface function
# -----------------------------------------------------------------------------
def naca0012_y_and_slope(x_fraction: float) -> tuple[float, float]:
    """Return upper-surface Y (mm) and dY/dx_chord (dimensionless).

    x_fraction is measured from leading edge to trailing edge, 0..1.
    """
    u = float(np.clip(x_fraction, 1.0e-5, 1.0 - 1.0e-5))
    t = NACA_THICKNESS_RATIO
    shape = (
        0.2969 * np.sqrt(u)
        - 0.1260 * u
        - 0.3516 * u**2
        + 0.2843 * u**3
        - 0.1015 * u**4
    )
    y = 5.0 * t * CHORD_MM * shape

    dshape_du = (
        0.2969 / (2.0 * np.sqrt(u))
        - 0.1260
        - 2.0 * 0.3516 * u
        + 3.0 * 0.2843 * u**2
        - 4.0 * 0.1015 * u**3
    )
    dy_du = 5.0 * t * CHORD_MM * dshape_du
    dy_dx_chord = dy_du / CHORD_MM
    return float(y), float(dy_dx_chord)


def unit(vector: np.ndarray) -> np.ndarray:
    length = float(np.linalg.norm(vector))
    if length < 1.0e-12:
        raise ValueError("Cannot normalize a zero-length vector.")
    return vector / length


def wing_surface_frame(span_x: float, chord_fraction: float):
    """Return surface point, downstream tangent, and outward normal in XYZ."""
    y, slope = naca0012_y_and_slope(chord_fraction)
    z = LEADING_EDGE_Z - chord_fraction * CHORD_MM
    point = np.array([span_x, y, z], dtype=float)

    # u increases from leading edge to trailing edge, which is global -Z.
    tangent_downstream = unit(np.array([0.0, slope, -1.0]))
    normal_outward = unit(np.array([0.0, 1.0, slope]))
    return point, tangent_downstream, normal_outward


def rotation_matrix_for_flow_axis(flow_axis: str, downstream: np.ndarray, normal: np.ndarray):
    """Map local denticle +Z to surface normal and local X or Y upstream/downstream."""
    flow_axis = flow_axis.upper()
    if FLOW_DIRECTION.lower() == "upstream":
        axis_direction = -1.0
    elif FLOW_DIRECTION.lower() == "downstream":
        axis_direction = 1.0
    else:
        raise ValueError('FLOW_DIRECTION must be "upstream" or "downstream".')
    selected_flow_direction = axis_direction * downstream
    if flow_axis == "X":
        local_x_world = selected_flow_direction
        local_y_world = unit(np.cross(normal, selected_flow_direction))
    elif flow_axis == "Y":
        local_y_world = selected_flow_direction
        local_x_world = unit(np.cross(selected_flow_direction, normal))
    else:
        raise ValueError("flow_axis must be 'X' or 'Y'.")

    # Columns are the world directions of local STL X, Y, and Z.
    rotation = np.column_stack((local_x_world, local_y_world, normal))
    if not np.allclose(rotation.T @ rotation, np.eye(3), atol=1.0e-6):
        raise RuntimeError("Calculated denticle rotation is not orthonormal.")
    if np.linalg.det(rotation) < 0.999:
        raise RuntimeError("Calculated denticle rotation is not right-handed.")
    return rotation


def centered_positions(count: int, pitch: float, centre: float) -> np.ndarray:
    offsets = np.arange(count, dtype=float) - (count - 1) / 2.0
    return centre + offsets * pitch


def create_positions():
    """Return (span_x, chord_fraction) placements for preview or full layout."""
    usable_span = (SPAN_X_MAX - SPAN_X_MIN) * (1.0 - 2.0 * SPAN_MARGIN_FRACTION)
    span_pitch = usable_span / max(FULL_SPAN_COUNT - 1, 1)
    chord_pitch_fraction = (CHORD_END_FRACTION - CHORD_START_FRACTION) / max(FULL_CHORD_COUNT - 1, 1)

    if MAKE_FULL_ARRAY:
        span_positions = np.linspace(
            SPAN_X_MIN + SPAN_MARGIN_FRACTION * (SPAN_X_MAX - SPAN_X_MIN),
            SPAN_X_MAX - SPAN_MARGIN_FRACTION * (SPAN_X_MAX - SPAN_X_MIN),
            FULL_SPAN_COUNT,
        )
        chord_positions = np.linspace(CHORD_START_FRACTION, CHORD_END_FRACTION, FULL_CHORD_COUNT)
    else:
        # Make a compact patch near mid-span and mid-chord, but preserve the
        # intended final pattern pitch so the preview tests the real spacing.
        span_positions = centered_positions(PREVIEW_SPAN_COUNT, span_pitch, (SPAN_X_MIN + SPAN_X_MAX) / 2.0)
        chord_centre = (CHORD_START_FRACTION + CHORD_END_FRACTION) / 2.0
        chord_positions = centered_positions(PREVIEW_CHORD_COUNT, chord_pitch_fraction, chord_centre)

    if np.min(span_positions) < SPAN_X_MIN or np.max(span_positions) > SPAN_X_MAX:
        raise ValueError("Generated span positions fall outside the wing.")
    if np.min(chord_positions) <= 0.0 or np.max(chord_positions) >= 1.0:
        raise ValueError("Chordwise positions must be strictly between the leading and trailing edges.")

    placements = [(float(sx), float(cf)) for sx in span_positions for cf in chord_positions]
    return placements, span_pitch, chord_pitch_fraction * CHORD_MM


def load_denticle():
    if not DENTICLE_FILE.exists():
        raise FileNotFoundError(
            f"Cannot find {DENTICLE_FILE.name}. Put it in the same folder as this script."
        )

    mesh = trimesh.load(DENTICLE_FILE, force="mesh", process=True)
    if not isinstance(mesh, trimesh.Trimesh) or len(mesh.faces) == 0:
        raise ValueError("The denticle STL did not load as a non-empty triangle mesh.")

    mesh.remove_unreferenced_vertices()
    mesh.process(validate=True)

    print("Denticle STL check:")
    print(f"  Bounds (mm): {mesh.bounds.tolist()}")
    print(f"  Triangles: {len(mesh.faces)}")
    print(f"  Watertight: {mesh.is_watertight}")
    print(f"  Winding consistent: {mesh.is_winding_consistent}")

    if not mesh.is_watertight:
        print("WARNING: The denticle STL is not watertight after vertex merging.")
    if not mesh.is_winding_consistent:
        print("WARNING: Denticle triangle winding is inconsistent.")

    if not np.allclose(LOCAL_BASE_NORMAL, [0.0, 0.0, 1.0]):
        print("NOTE: This version expects local +Z to be the denticle's outward/base-normal axis.")

    bounds = mesh.bounds
    if USE_AUTO_BASE_REFERENCE:
        base_point = np.array([
            (bounds[0, 0] + bounds[1, 0]) / 2.0,
            (bounds[0, 1] + bounds[1, 1]) / 2.0,
            bounds[0, 2],
        ])
    else:
        base_point = CUSTOM_BASE_POINT.astype(float)

    near_base = mesh.vertices[:, 2] <= bounds[0, 2] + 0.05
    print(f"  Vertices within 0.05 mm of minimum local Z: {int(near_base.sum())}")
    print("  Assumed base reference point:", base_point.round(5).tolist())
    print("  Assumption: local +Z is outward from the mounting/base side.")
    return mesh, base_point


def build_array(denticle: trimesh.Trimesh, base_point: np.ndarray, placements, flow_axis: str):
    copies = []
    csv_rows = []

    local_vertices = denticle.vertices - base_point
    faces = denticle.faces

    for index, (span_x, chord_fraction) in enumerate(placements, start=1):
        surface_point, downstream, normal = wing_surface_frame(span_x, chord_fraction)
        rotation = rotation_matrix_for_flow_axis(flow_axis, downstream, normal)
        target = surface_point + normal * BASE_OFFSET_MM
        world_vertices = local_vertices @ rotation.T + target

        copy = trimesh.Trimesh(vertices=world_vertices, faces=faces, process=False)
        copies.append(copy)

        csv_rows.append({
            "index": index,
            "flow_axis_on_denticle": flow_axis,
            "span_X_mm": span_x,
            "chord_fraction_LE_to_TE": chord_fraction,
            "surface_Y_mm": surface_point[1],
            "surface_Z_mm": surface_point[2],
            "normal_X": normal[0],
            "normal_Y": normal[1],
            "normal_Z": normal[2],
        })

    result = trimesh.util.concatenate(copies)
    return result, csv_rows


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    denticle, base_point = load_denticle()
    placements, span_pitch, chord_pitch = create_positions()

    print("\nWing coordinate assumptions:")
    print(f"  Span X: {SPAN_X_MIN:.3f} to {SPAN_X_MAX:.3f} mm")
    print(f"  Chord: {CHORD_MM:.3f} mm, leading edge at Z={LEADING_EDGE_Z:.3f} mm")
    print("  Upper surface: +Y")
    print(f"  Denticle axis direction: {FLOW_DIRECTION} (upstream = toward leading edge)")
    print(f"\nArray pitch inherited from {FULL_SPAN_COUNT} x {FULL_CHORD_COUNT} layout:")
    print(f"  Spanwise pitch: {span_pitch:.3f} mm")
    print(f"  Chordwise pitch: {chord_pitch:.3f} mm")
    print(f"\nGenerating {len(placements)} denticles per orientation...")

    for flow_axis in LOCAL_FLOW_AXES_TO_TEST:
        array_mesh, rows = build_array(denticle, base_point, placements, flow_axis)
        stl_path = OUTPUT_DIR / f"full_56x20_local_{flow_axis}_points_{FLOW_DIRECTION}.stl"
        array_mesh.export(stl_path)

        csv_path = OUTPUT_DIR / f"full_56x20_local_{flow_axis}_points_{FLOW_DIRECTION}.csv"
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

        print(f"  Exported: {stl_path}")
        print(f"  Exported: {csv_path}")
        print(f"  Output triangles: {len(array_mesh.faces)}")

    print("\nNEXT:")
    print("  1. Import the full-array STL into SolidWorks or SpaceClaim alongside NACA WING.step.")
    print("  2. Do not auto-scale either file; both use millimetre coordinates.")
    print("  3. Check whether the denticle bases sit on the +Y upper surface without gaps or penetration.")
    print("  4. Confirm the selected local X axis points toward the leading edge as intended.")
    print("  5. This is a geometry array, NOT yet CFD-ready; validate contact, intersections and mesh quality.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nERROR: {exc}")
        sys.exit(1)
