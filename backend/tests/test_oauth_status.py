from backend.app import create_app


def main():
    app = create_app()
    client = app.test_client()
    resp = client.get('/auth/oauth_status')
    print('status_code:', resp.status_code)
    print('json:', resp.get_json())


if __name__ == '__main__':
    main()
