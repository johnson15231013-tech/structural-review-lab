# Structural Review Lab

A portfolio demo for comparing axial forces from two structural calculation reports. It grew out of the same review habit as a CAD beam-label reconciliation workflow: match records first and keep each source visible. All examples are fictional.

## Reproduce the review

Requires Python 3.10+ and uses the standard library. Run from the repository root:

```console
python review.py examples/report-a.csv examples/report-b.csv > comparison.csv
python -B -m unittest -v
```

Each input row has a member ID, load case, axial force, force unit (N, kN, or MN), and sign convention (`compression_positive` or `tension_positive`). Rows are matched by member and load case even when file order differs. Output includes each source filename and line, the original values and conventions, both forces in compression-positive kN, and a status. Missing counterparts and duplicate keys are handled explicitly. The comparison default is 0.01 kN and can be overridden with `--tolerance-kn`. This is a file-comparison tolerance.

| Member | Report A | Report B | Result |
| --- | --- | --- | --- |
| DEMO-B01 | +120 kN, compression positive | -120,000 N, tension positive | Agree after normalization |
| DEMO-B02 | +108 kN, compression positive | -100 kN, tension positive | Review the remaining 8 kN difference |
| DEMO-B03 / DEMO-B04 | Present in one report each | Missing counterpart | Check the export scope |

## Structural system selection

Consider a fictional office floor with an 8 m by 8 m grid, a fixed 3.8 m floor-to-floor height, a 2.7 m clear-height target, and service routes through the main corridor. Compare each option against this brief before committing to a layout.

| Scheme | What to check first | Evidence to keep |
| --- | --- | --- |
| Reinforced-concrete beam and slab | Beam downstands at corridor service crossings and beam deflection | Coordinated section and serviceability results |
| Reinforced-concrete flat slab | Punching around columns, openings near supports, and long-term slab deflection | Column-zone layouts and punching and deflection checks |
| Composite steel framing | Installed depth with fire protection, sequencing, and erection access | Typical framing section, erection assumptions, and temporary-stage checks |

The comparison records trade-offs and evidence still needed. Engineers review the supporting analyses before making a selection.

## AI-assisted development plan

A scoped Grok Build task is to propose regression tests for duplicate keys, unsupported units, and reordered input. Give the agent only the synthetic fixture and CSV schema, then check the diff and test outputs before merging. A later reporting experiment can turn the comparison CSV into a short review note that cites source rows and leaves missing inputs visible. The comparison arithmetic is deterministic Python.
