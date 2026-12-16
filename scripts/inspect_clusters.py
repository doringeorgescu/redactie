"""Afișează grupurile pentru unul sau mai multe praguri: inspect_clusters.py 0.15 0.2"""

import sys

from redactie import clustering, settings

articles = clustering.load_articles()
for threshold in [float(x) for x in sys.argv[1:]] or [clustering.DISTANCE_THRESHOLD]:
    groups = clustering.group(articles, threshold)
    print(f"\n===== prag {threshold}: {len(articles)} articole, {len(groups)} povești =====")
    for number, group in enumerate(groups[: settings.max_stories()], 1):
        owners = len({a["owner"] for a in group})
        print(f"\n{number}. {len(group)} surse, {owners} proprietari")
        for article in group:
            print(f"   [{article['source']}] {article['title'][:110]}")
