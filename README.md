# localaiscore

Python client for [Local AI Score](https://localaiscore.com/). Local AI Score measures how often ChatGPT, Claude and Perplexity name a local business when customers ask for a recommendation. This package reads your results. It has no dependencies and is read-only.

The package is not on PyPI yet. Until then, install it from this repository:

```
pip install git+https://github.com/localaiscore/localaiscore-python
```

Create a key under **Connect AI** in your [account](https://localaiscore.com/login) and set it as `LOCALAISCORE_API_KEY`.

```python
from localaiscore import Client

client = Client()
for company in client.companies():
    if company["kind"] == "company" and company["last_measured"]:
        score = client.score(company["id"])
        print(score["company"], score["score_percent"], score["by_ai_percent"])
```

On the command line:

```
localaiscore companies
localaiscore score 12
localaiscore ranking 12
```

[API documentation](https://localaiscore.com/api/). Also available: `questions`, `sources` and `tasks`. Errors raise `LocalAIScoreError`.

AI answers vary from one run to the next. `score()["change"]["result"]` only says `up` or `down` if the difference is larger than chance. [How we measure](https://localaiscore.com/methodology/).

License: MIT
