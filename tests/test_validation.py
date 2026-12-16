from redactie import validation

TEXT = "Ministrul a spus: „Salariul minim va creşte în 2027” — a declarat joi."


def test_quote_matches_despite_typography():
    assert validation.quote_in_text('"Salariul minim va crește în 2027".', TEXT)


def test_invented_quote_is_rejected():
    assert not validation.quote_in_text("Salariul minim va scădea în 2027", TEXT)
    assert not validation.quote_in_text("", TEXT)


def test_divergence_without_two_verified_sources_is_dropped():
    comparison = {
        "shared_facts": [{"fact": "f", "supported_by": ["a", "inventata"]}],
        "divergences": [{"topic": "t", "versions": [
            {"source": "a", "claim": "c", "quote": "Salariul minim va crește"},
            {"source": "b", "claim": "c", "quote": "ceva inventat complet"},
        ]}],
        "omissions": [{"source": "a", "missing": "m"}, {"source": "x", "missing": "m"}],
    }
    result = validation.validate_comparison(comparison, {"a": TEXT, "b": TEXT})
    assert result == {"shared_facts": [], "divergences": [],
                      "omissions": [{"source": "a", "missing": "m"}]}


def test_bs_flag_needs_real_quote_and_gets_url_from_database():
    flags = [{"source": "a", "quote": "Salariul minim va crește", "url": "gresit"},
             {"source": "a", "quote": "nu există în text", "url": "x"}]
    result = validation.validate_bs_report({"flags": flags}, {"a": TEXT}, {"a": "https://a"})
    assert result == {"flags": [{**flags[0], "url": "https://a"}]}
