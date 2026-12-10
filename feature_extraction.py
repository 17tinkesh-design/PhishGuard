import pandas as pd
import ipaddress
import os
from urllib.parse import urlsplit


SUSPICIOUS_KEYWORDS = [
    "login", "verify", "account", "update",
    "password", "signin", "bank", "confirm",
    "wallet", "billing", "auth"
]

SHORTENERS = [
    "bit.ly", "tinyurl.com", "t.co", "goo.gl",
    "is.gd", "cutt.ly", "ow.ly", "buff.ly"
]


def extract_features(url):

    url = str(url).strip()
    parsed = urlsplit(url)

    hostname = parsed.hostname or ""
    url_lower = url.lower()

    url_length = len(url)
    hostname_length = len(hostname)
    path_length = len(parsed.path)
    query_length = len(parsed.query)

    digit_count = sum(char.isdigit() for char in url)

    digit_ratio = (
        digit_count / url_length if url_length else 0
    )

    try:
        ipaddress.ip_address(hostname)
        has_ip = 1
    except ValueError:
        has_ip = 0

    domain_parts = hostname.split(".")

    subdomain_count = max(
        0, len(domain_parts) - 2
    )

    suspicious_keyword_count = sum(
        url_lower.count(word)
        for word in SUSPICIOUS_KEYWORDS
    )

    has_suspicious_keyword = int(
        suspicious_keyword_count > 0
    )

    has_shortener = int(
        any(
            hostname == domain
            or hostname.endswith("." + domain)
            for domain in SHORTENERS
        )
    )

    try:
        has_port = int(parsed.port is not None)
    except ValueError:
        has_port = 0

    return {
        "url_length": url_length,
        "hostname_length": hostname_length,
        "path_length": path_length,
        "query_length": query_length,
        "dot_count": url.count("."),
        "hyphen_count": url.count("-"),
        "at_count": url.count("@"),
        "question_count": url.count("?"),
        "equal_count": url.count("="),
        "underscore_count": url.count("_"),
        "percent_count": url.count("%"),
        "digit_count": digit_count,
        "digit_ratio": digit_ratio,
        "has_https": int(parsed.scheme.lower() == "https"),
        "has_ip": has_ip,
        "subdomain_count": subdomain_count,
        "suspicious_keyword_count": suspicious_keyword_count,
        "has_suspicious_keyword": has_suspicious_keyword,
        "has_shortener": has_shortener,
        "has_punycode": int("xn--" in hostname.lower()),
        "has_port": has_port,
        "path_depth": len([
            part for part in parsed.path.split("/") if part
        ]),
        "has_fragment": int(bool(parsed.fragment))
    }


# Run dataset extraction only when this file is executed directly
if __name__ == "__main__":

    input_path = "dataset/cleaned_urls.csv"
    output_path = "dataset/extracted_features.csv"

    if not os.path.exists(input_path):
        raise FileNotFoundError("Cleaned dataset not found!")

    df = pd.read_csv(input_path)

    features_df = pd.DataFrame(
        df["URL"].apply(extract_features).tolist()
    )

    features_df.insert(0, "URL", df["URL"].values)
    features_df["label"] = df["label"].values

    features_df.to_csv(output_path, index=False)

    print("Feature extraction completed!")
    print("Total Records:", len(features_df))
    print("Total Features:", len(features_df.columns) - 2)
    print("Saved:", output_path)