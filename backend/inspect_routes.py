#!/usr/bin/env python3
"""Print routes registered in concentration_backend.app"""
import concentration_backend as cb

app = cb.app

print('Rules:')
for rule in app.url_map.iter_rules():
    methods = ','.join(sorted(rule.methods))
    print(f"{rule.rule} -> methods: {methods} endpoint: {rule.endpoint}")
