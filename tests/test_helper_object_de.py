"""Verify the consumption model serialization contract."""

from pyecotrend_ista.helper_object_de import CombinedData, Date, SumByYear


def test_combined_data_from_dict() -> None:
    """Read nested dates and consumption rows from saved data."""
    data = {
        "date": {"month": 5, "year": 2024},
        "consumptions": [
            {
                "type": "heating",
                "value": "35",
                "unit": "kWh",
                "additionalValue": None,
                "additionalUnit": None,
                "estimated": False,
                "comparedConsumption": None,
                "comparedCost": None,
                "averageConsumption": None,
            }
        ],
        "costs": [],
        "unused": True,
    }

    model = CombinedData.from_dict(data)

    assert model.date == Date(month=5, year=2024)
    assert model.consumptions[0].value == 35.0
    assert model.consumptions[0].comparedCost is None
    assert "unused" not in model.to_dict()
    assert CombinedData.from_json(model.to_json()) == model


def test_sum_by_year_restores_integer_keys() -> None:
    """Preserve integer years and defaults after a JSON round trip."""
    model = SumByYear.from_json('{"heating": {"2024": 35.0}}')

    assert model.heating == {2024: 35.0}
    assert model.water is None
    assert SumByYear.from_json(model.to_json()) == model
