# website

Static Vite site for this study. build/project_data.py writes public/data.json from the results and asserts that every shown value is a claims.json display value; build/check_projection.py checks the projection; tools/check_export.py checks an exported case report against data.json and the result files.

```
npm ci
npm run build    # writes dist/
npm run check    # projection check
npm run preview
python3 tools/check_export.py ../qa/exports/case-report-seeds-released.json
```

SITE_BASE sets the base path (default "./").
