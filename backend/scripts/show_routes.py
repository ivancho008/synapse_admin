from backend.app import create_app


def main():
    app = create_app()
    print('Registered blueprints:', list(app.blueprints.keys()))
    print('Registered routes:')
    for rule in sorted(app.url_map.iter_rules(), key=lambda r: r.rule):
        print(rule.rule, '->', rule.endpoint)


if __name__ == '__main__':
    main()
