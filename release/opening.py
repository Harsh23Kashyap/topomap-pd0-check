"""Lead with the sealed comparison and keep the paper context available."""
from pathlib import Path

page = Path("website/dist/index.html")
html = page.read_text()
before = '<h1 id="question">Does a TopoMap layout keep the data\'s 0-dimensional persistence diagram?</h1>'
after = '<h1 id="question">Does the Python TopoMap layout preserve PD0?</h1>'
assert html.count(before) == 1
html = html.replace(before, after, 1)
start = html.index('          <h2 class="kicker">The paper\'s claim</h2>')
end = html.index('\n        </div>', start)
opening = html[start:end]
paper = opening.split('\n')[1]
assert 'Proposition 1' in paper
assert 'float64 storage' in opening and '3 of 3' in opening and 'inconclusive' in opening
revised = '''          <p class="finding">Neither version exceeded the error tolerance on any of the three data sets in the sealed float64 test.</p>
          <dl class="sealed-comparison" aria-label="Violations above the tolerance">
            <div><dt>Corrected union</dt><dd>0 violations</dd></div>
            <div><dt>Released union</dt><dd>0 violations</dd></div>
          </dl>
          <p>The tie leaves the effect of the union fix inconclusive.</p>
          <p class="action"><a class="button primary" href="#bench">Compare saved runs</a></p>
          <details>
            <summary>What PD0 means and what the paper proved</summary>
''' + paper + '''
            <p>PD0 tracks when connected groups merge as the distance threshold grows. The tolerance in this test was 1e-5 of the largest input death time.</p>
          </details>'''
styles = '''<style>
.sealed-comparison {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0.6rem;margin:1rem 0}
.sealed-comparison div {border-block-start:1px solid currentColor;padding-block-start:0.5rem}
.sealed-comparison dt {font-size:0.875rem}
.sealed-comparison dd {margin:0.15rem 0 0;font-weight:700}
</style>'''
assert html.count('</head>') == 1
html = (html[:start] + revised + html[end:]).replace('</head>', styles + '\n</head>', 1)
bench = '<section id="bench" class="bench"'
assert html.count(bench) == 1
page.write_text(html.replace(bench, '<section id="bench" tabindex="-1" class="bench"', 1))
