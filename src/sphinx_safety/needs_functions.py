# MIT License — Copyright (c) 2016-2025 useblocks GmbH
"""
Custom Sphinx-Needs dynamic functions for the safety classification docs.

``calculate_tcl`` computes the Tool Confidence Level (TCL) for a ``usecase``
need according to ISO 26262-8:2018, clause 11.4.5, Table 3.
"""

# ISO 26262-8:2018, clause 11.4.5, Table 3 — Tool Confidence Level lookup table.
# Key: (TI, TD) → TCL  (all values as strings)
_TCL_TABLE: dict[tuple[str, str], str] = {
    ("1", "1"): "1",
    ("1", "2"): "1",
    ("1", "3"): "1",
    ("2", "1"): "1",
    ("2", "2"): "2",
    ("2", "3"): "3",
}


def calculate_tcl(app, need, needs, *args, **kwargs):
    """Return the Tool Confidence Level (TCL) for a ``usecase`` need.

    Reads ``ti`` from the use case. TI1 gives ``"1"`` whatever the linked
    features are. For TI2 the worst-case TD (highest numeric value) of the
    ``td`` fields of all linked ``feature`` needs (field ``features``) is
    looked up according to ISO 26262-8:2018, clause 11.4.5, Table 3.
    Features with ``si`` = ``no`` are skipped. Features with ``si`` unset
    (undetermined) and no numeric TD are skipped too, which is not
    conservative: such a feature cannot raise the TCL.

    Returns ``"tbd"`` when TI is missing or invalid. For TI2 it also returns
    ``"tbd"`` when there are no linked features, a linked feature ID is
    unknown, a feature with ``si`` = ``yes`` has no numeric TD, or no linked
    feature that is not skipped carries a numeric TD.
    """
    if need is None:
        return "tbd"

    ti = (need.get("ti") or "").strip()
    if ti not in ("1", "2"):
        return "tbd"
    if ti == "1":
        return "1"

    feature_ids = need.get("features") or []
    if not feature_ids:
        return "tbd"

    worst_td: int | None = None
    for fid in feature_ids:
        feature = needs.get(fid)
        if feature is None:
            return "tbd"
        # Features with no safety impact (si=no) do not need a TD value
        # and must not influence the TCL result.
        si = (feature.get("si") or "").strip()
        if si == "no":
            continue
        td_raw = (feature.get("td") or "").strip()
        if td_raw in ("1", "2", "3"):
            td_int = int(td_raw)
            if worst_td is None or td_int > worst_td:
                worst_td = td_int
        elif si == "yes":
            # Safety-relevant feature without a TD value → result incomplete.
            return "tbd"
        # TODO(R16): si="" (undetermined) without td is skipped. That is not
        # conservative: the skipped feature cannot raise the TCL (M-02).

    if worst_td is None:
        return "tbd"

    return _TCL_TABLE.get((ti, str(worst_td)), "tbd")
