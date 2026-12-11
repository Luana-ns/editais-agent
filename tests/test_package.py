import editais_agent


def test_package_exposes_version() -> None:
    assert editais_agent.__version__ == "0.0.1"
