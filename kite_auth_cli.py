import argparse

from dotenv import load_dotenv

from kite_client import KiteClient


def main() -> int:
    parser = argparse.ArgumentParser(description="Kite Connect auth helper")
    parser.add_argument("--request-token", type=str, default=None, help="Request token from Kite login redirect")
    parser.add_argument(
        "--save-token",
        type=str,
        default=None,
        help="Optional path to save the access token (plain text)",
    )
    args = parser.parse_args()

    load_dotenv()
    client = KiteClient.from_env()

    if not args.request_token:
        print("Open this URL to authenticate and obtain request_token:")
        print(client.login_url())
        return 0

    access_token = client.generate_session(args.request_token)
    print("Access token:")
    print(access_token)

    if args.save_token:
        with open(args.save_token, "w", encoding="utf-8") as f:
            f.write(access_token)
        print(f"Saved access token to {args.save_token}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
