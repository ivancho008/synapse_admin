from app import create_app


def main():
    app = create_app()
    print('App created OK. GOOGLE_OAUTH_CLIENT_ID in config:', 'GOOGLE_OAUTH_CLIENT_ID' in app.config)


if __name__ == '__main__':
    main()
