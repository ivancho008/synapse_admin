import sys
sys.path.append('backend')
from backend.app import create_app


def main():
    app = create_app()
    print('App created OK (from run_app_test)')


if __name__ == '__main__':
    main()
