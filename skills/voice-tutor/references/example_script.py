# Narration for "How HTTP caching saves a trip". Each scene has a title, its
# sentences, and its visual. In a sentence, `say` overrides what is spoken
# when the written form reads badly aloud. Visual parts carry data-at=N: they
# appear when sentence N of the scene starts (0-based); data-hl=N highlights
# them while it plays.

SCENES = [
    {
        "title": "The short version",
        "lines": [
            "A browser can reuse a file it already downloaded, instead of asking for it again.",
            "The server decides how long that's safe, with one header.",
            "When the time runs out, the browser asks a cheap question: has this changed?",
            "Here's how the pieces fit.",
        ],
        "visual": """
<div class="row">
  <div class="card" data-at="0"><b>Browser</b><span>keeps a copy</span></div>
  <div class="arrow" data-at="1">→</div>
  <div class="card brand" data-at="1"><b>Cache-Control</b><span>how long it stays fresh</span></div>
  <div class="arrow" data-at="2">→</div>
  <div class="card ok" data-at="2"><b>Has it changed?</b><span>a small check, not a download</span></div>
</div>""",
    },
    {
        "title": "Fresh means no trip",
        "lines": [
            {"text": "The server sends Cache-Control: max-age=3600 with the file.",
             "say": "The server sends a cache control header, with a max age of thirty six hundred, along with the file."},
            "That means the copy is fresh for one hour.",
            "For that hour, the browser uses its copy and sends nothing to the server.",
        ],
        "visual": """
<div class="code" data-at="0">
  <div class="ln"><span class="k">HTTP/1.1</span> 200 OK</div>
  <div class="ln" data-hl="1"><span class="k">Cache-Control:</span> max-age=3600</div>
  <div class="ln"><span class="k">ETag:</span> "v7"</div>
</div>
<p class="note" data-at="2">For the next hour: no request at all.</p>""",
    },
    {
        "title": "The version tag",
        "lines": [
            {"text": "The same reply carries an ETag.",
             "say": "The same reply carries an E tag."},
            "It's a label for this exact version of the file.",
            "When the file changes, the server gives it a new label.",
        ],
        "visual": """
<div class="row">
  <div class="pill" data-at="1">"v7" = today's file</div>
  <div class="arrow" data-at="2">→</div>
  <div class="pill ok" data-at="2">"v8" = after an edit</div>
</div>""",
    },
    {
        "title": "Stale means ask",
        "lines": [
            "After the hour, the copy is stale. The browser doesn't throw it away.",
            {"text": "It asks the server again, and adds If-None-Match with the label it has.",
             "say": "It asks the server again, and adds an if none match header with the label it has."},
            "In plain words: send the file only if it isn't version seven.",
        ],
        "visual": """
<div class="code" data-at="1">
  <div class="ln"><span class="k">GET</span> /app.js</div>
  <div class="ln add"><span class="k">If-None-Match:</span> "v7"</div>
</div>
<p class="note" data-at="2">"Send it only if it changed."</p>""",
    },
    {
        "title": "Two possible answers",
        "lines": [
            {"text": "If nothing changed, the server says 304 Not Modified, with no file attached.",
             "say": "If nothing changed, the server says three oh four, not modified, with no file attached."},
            "The browser keeps its copy, fresh for another hour.",
            "If the file did change, the server sends the new file and its new label, as usual.",
        ],
        "visual": """
<div class="rule">
  <div class="half" data-at="0" data-hl="1"><h4>unchanged</h4><div class="pill ok">304 Not Modified</div><span>no body; reuse the copy</span></div>
  <div class="half" data-at="2"><h4>changed</h4><div class="pill">200 OK</div><span>new file, ETag "v8"</span></div>
</div>""",
    },
    {
        "title": "Two settings people mix up",
        "lines": [
            {"text": "no-cache doesn't mean don't cache.",
             "say": "No cache doesn't mean don't cache."},
            "It means keep the copy, but check with the server every time before using it.",
            {"text": "no-store is the one that means never keep a copy.",
             "say": "No store is the one that means never keep a copy."},
        ],
        "visual": """
<table class="t">
  <tr><th>Header</th><th>Keeps a copy?</th><th>Asks first?</th></tr>
  <tr data-at="1"><td><code>no-cache</code></td><td>yes</td><td>every time</td></tr>
  <tr data-at="2"><td><code>no-store</code></td><td>no</td><td>nothing to ask about</td></tr>
</table>""",
    },
    {
        "title": "Recap",
        "lines": [
            "Fresh copies cost nothing.",
            "Stale copies cost one small question.",
            "Only a changed file costs a full download.",
        ],
        "visual": """
<ol class="steps">
  <li data-at="0">Fresh: use the copy, no request</li>
  <li data-at="1">Stale: ask with the label, get 304</li>
  <li data-at="2">Changed: download the new file</li>
</ol>""",
    },
]
