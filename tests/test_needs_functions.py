# MIT License — Copyright (c) 2016-2025 useblocks GmbH
import pytest

from sphinx_safety.needs_functions import calculate_tcl


def _features(**tds):
    return {fid: {"si": "yes", "td": td} for fid, td in tds.items()}


@pytest.mark.parametrize("td", ["1", "2", "3"])
def test_ti1_gives_tcl1_for_every_td(td):
    need = {"ti": "1", "features": ["FE_A"]}
    assert calculate_tcl(None, need, _features(FE_A=td)) == "1"


@pytest.mark.parametrize(
    "features, needs",
    [
        (["FE_MISSING"], {}),
        (["FE_A"], {"FE_A": {"si": "yes"}}),
        ([], {}),
    ],
    ids=["unknown_feature", "feature_without_td", "no_features"],
)
def test_ti1_ignores_features(features, needs):
    assert calculate_tcl(None, {"ti": "1", "features": features}, needs) == "1"


@pytest.mark.parametrize("td, expected", [("1", "1"), ("2", "2"), ("3", "3")])
def test_ti2_maps_td_to_tcl(td, expected):
    need = {"ti": "2", "features": ["FE_A"]}
    assert calculate_tcl(None, need, _features(FE_A=td)) == expected


def test_ti2_worst_td_over_linked_features_decides():
    need = {"ti": "2", "features": ["FE_A", "FE_B", "FE_C"]}
    assert calculate_tcl(None, need, _features(FE_A="1", FE_B="3", FE_C="2")) == "3"


def test_ti2_unknown_feature_gives_tbd_even_if_others_have_td():
    need = {"ti": "2", "features": ["FE_A", "FE_MISSING"]}
    assert calculate_tcl(None, need, _features(FE_A="1")) == "tbd"


@pytest.mark.parametrize("ti", [None, "", "0", "3", "x"])
def test_missing_or_invalid_ti_gives_tbd(ti):
    need = {"features": ["FE_A"]}
    if ti is not None:
        need["ti"] = ti
    assert calculate_tcl(None, need, _features(FE_A="1")) == "tbd"


@pytest.mark.parametrize("td", ["", "3"])
def test_ti2_skips_feature_with_si_no(td):
    need = {"ti": "2", "features": ["FE_A", "FE_B"]}
    needs = {"FE_A": {"si": "yes", "td": "1"}, "FE_B": {"si": "no", "td": td}}
    assert calculate_tcl(None, need, needs) == "1"


def test_ti2_skips_undetermined_si_without_td():
    # Not conservative: the undetermined feature cannot raise the TCL.
    # Pinned until R16 changes it on purpose.
    need = {"ti": "2", "features": ["FE_A", "FE_B"]}
    needs = {"FE_A": {"si": "yes", "td": "1"}, "FE_B": {"si": ""}}
    assert calculate_tcl(None, need, needs) == "1"


def test_ti2_si_yes_without_td_gives_tbd():
    need = {"ti": "2", "features": ["FE_A", "FE_B"]}
    needs = {"FE_A": {"si": "yes", "td": "1"}, "FE_B": {"si": "yes"}}
    assert calculate_tcl(None, need, needs) == "tbd"
