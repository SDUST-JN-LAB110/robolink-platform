from common import admin_token, get, user_token


def run():
    token = user_token()
    print(get("/auth/me", token))
    admin = admin_token()
    print(get("/auth/me", admin))


if __name__ == "__main__":
    run()

