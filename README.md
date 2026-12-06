# Structural Review Lab

A portfolio demo inspired by a CAD beam-label reconciliation workflow. The example uses entirely fictional member IDs and report values. It demonstrates a second review task: reconciling axial-force sign conventions before comparing results.

## Run

`python review.py`

The script compares two reports for the same member and load case, expresses both values in kN with compression positive, and keeps the source labels in the output. In the sample, the first pair agrees after normalization (120 and -120 kN in the original reports). The second pair still differs by 8 kN.

## Structural system selection

For a fictional office floor, compare a concrete beam-and-slab layout, a flat slab, and composite steel framing against the same brief: column grid, clear height, facade constraints, and construction sequence. Record what controls each option:

| Option | Review focus |
| --- | --- |
| Beam and slab | Beam depth, service routes, and deflection under service loads |
| Flat slab | Punching shear at columns, long-term deflection, and openings near supports |
| Composite framing | Structural depth, erection sequence, and fire protection |

The table is an example of a review record. The script checks consistency of supplied report values. Member capacity, deflection, crack width, and system selection require separate engineering analysis.

## Planned AI-assisted workflow

Use Grok Build to help write importers and regression tests using synthetic reports. An AI assistant could draft a comparison note from validated rows, cite the source entry for each discrepancy, and flag missing assumptions for engineer review. The comparison arithmetic stays in code.
