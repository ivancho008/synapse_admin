from app import app
for r in sorted(app.url_map.iter_rules(), key=lambda r: r.rule):
    print(f"{r.rule} -> {','.join(sorted(r.methods))} -> endpoint={r.endpoint}")
