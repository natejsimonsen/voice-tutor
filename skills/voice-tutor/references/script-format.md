# Tutorial script format

A script is a Python file that defines `SCENES`, a list of scenes. A full
example is `example_script.py`: a 7-scene walkthrough of HTTP caching.

```python
SCENES = [
    {
        "title": "What policy-bot is",          # chapter name and scene heading
        "lines": [                              # one sentence per entry, spoken in order
            "policy-bot is a GitHub App.",
            {"text": "It reads .policy.yml from main.",          # shown as the caption
             "say": "It reads the policy file from main."},      # spoken instead
        ],
        "visual": """<div class="row">
  <div class="card" data-at="0"><b>Pull request</b><span>#1234</span></div>
  <div class="arrow" data-at="1">→</div>
  <div class="card brand" data-at="1"><b>policy-bot</b></div>
</div>""",
    },
]
```

## Timing

Each sentence is voiced on its own, so its start time is exact. In a visual:

- `data-at="N"`: the element fades in when sentence N (0-based, in this scene) starts.
- `data-hl="N"`: the element is highlighted while sentence N plays.

Elements without `data-at` show for the whole scene. Aim for one new thing per
sentence: the picture should build as the narrator talks about it.

## Building blocks

All of these follow light and dark mode through the page's `--zds-*` tokens.

| Class | Looks like |
|---|---|
| `row` (`row top` to align tops) | a wrapping row of items |
| `card` + `<b>title</b><span>detail</span>` | a box; add `brand`, `ok` or `warn` for an accent |
| `arrow`, `and`, `or` | connectors between cards |
| `pill` (`pill ok`) | a rounded status badge |
| `note` | a muted line under the picture |
| `rule` > `half` + `<h4>` | two side-by-side panels |
| `group` (`group skip` = faded) + `opt` + `or` | a dashed box of options |
| `code` > `ln` with `<span class="k">key:</span>` | a code card; `ln strike` crosses a line out, `ln add` marks it new, `swap` shows a replacement |
| `chips` > `chip` (`chip ok`, `chip lock`) | tags |
| `ul.ticks` | a checklist |
| `table.t` | a table; rows can carry `data-at` |
| `cmp` > `h4` + `vs` | a comparison column |
| `ol.steps` > `li` (`li.bad` = red) | numbered steps |

Anything else: plain HTML inside the scene, styled with `--zds-*` tokens.
Keep each scene to what fits in about 330px of height.

## Writing the narration

- Write for the ear: short sentences, one idea each, no parentheses.
- Lead with the bottom line in scene 1, then build up.
- Use `say` for anything that reads badly aloud: file names (`.policy.yml` →
  "the policy file"), `[bot]` accounts, `snake_case` names, slashes, and words
  Kokoro mangles (`codeowner` → "code owner").
- Every fact in the script is a claim; check it before it's voiced.
