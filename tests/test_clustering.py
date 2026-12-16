from redactie import clustering


def article(number, source, vector, owner=None):
    return {"id": number, "title": f"t{number}", "embedding": vector,
            "source": source, "owner": owner or source}


def test_group_needs_three_sources_and_keeps_one_article_per_source():
    same = [article(1, "a", [1, 0]), article(2, "a", [1, 0.05]),
            article(3, "b", [1, 0.02]), article(4, "c", [1, 0.01])]
    other = [article(5, "a", [0, 1]), article(6, "b", [0.01, 1])]
    [group] = clustering.group(same + other, threshold=0.2)
    assert sorted(a["source"] for a in group) == ["a", "b", "c"]
