"""Render a GitHub-compatible card from Re4r0's public TryHackMe profile."""

import json
from pathlib import Path
from urllib.request import Request, urlopen

USERNAME = "Re4r0"
PROFILE_API = f"https://tryhackme.com/api/v2/public-profile?username={USERNAME}"
INDIA_MONTHLY_API = "https://tryhackme.com/api/v2/leaderboards/general?period=monthly&country=in"
LEAGUE_TIERS = {"bronze", "silver", "gold", "platinum", "sapphire", "ruby", "diamond"}
CARD_PATH = Path(__file__).resolve().parents[1] / "assets" / "tryhackme.svg"
METRICS = (
    ("completedRoomsNumber", "Rooms"),
    ("badgesNumber", "Badges"),
    ("streak", "Day streak"),
    ("rank", "Global rank"),
)


def india_monthly_placement(response):
    data = response.get("data")
    users = data.get("users") if isinstance(data, dict) else None
    if response.get("status") != "success" or not isinstance(users, list):
        raise ValueError("TryHackMe did not return India's monthly leaderboard")

    for position, user in enumerate(users, start=1):
        if user.get("username") == USERNAME:
            return f"#{position:,}", "Public leaderboard position"

    placement = "Outside public top 50" if len(users) == 50 else "No public placement"
    return placement, "Exact rank requires sign-in"


def render_card(response, india_leaderboard):
    data = response.get("data")
    if (
        response.get("status") != "success"
        or not isinstance(data, dict)
        or data.get("username") != USERNAME
        or data.get("isPrivateProfile")
    ):
        raise ValueError("TryHackMe did not return the expected public profile")

    columns = []
    for index, (key, label) in enumerate(METRICS):
        value = data.get(key)
        if type(value) is not int or value < 0:
            raise ValueError(f"Missing or invalid TryHackMe metric: {key}")

        position = 24 + index * 119
        display_value = f"#{value:,}" if key == "rank" else f"{value:,}"
        columns.append(
            f'    <text x="{position}" y="97" fill="#f1f5f9" font-size="23" font-weight="700">{display_value}</text>\n'
            f'    <text x="{position}" y="119" fill="#a5b4c5" font-size="13">{label}</text>'
        )

    tier = data.get("leagueTier")
    league = tier.title() if isinstance(tier, str) and tier in LEAGUE_TIERS else "Tier unavailable"
    india_rank, india_note = india_monthly_placement(india_leaderboard)
    columns_svg = "\n".join(columns)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="500" height="224" viewBox="0 0 500 224" role="img" aria-labelledby="title">
  <title id="title">TryHackMe activity for {USERNAME}</title>
  <rect x="0.5" y="0.5" width="499" height="223" rx="12" fill="#141d2d" stroke="#35435a"/>
  <g font-family="system-ui, -apple-system, Segoe UI, sans-serif">
    <text x="24" y="36" fill="#a7e34b" font-size="20" font-weight="700">TryHackMe</text>
    <text x="476" y="36" text-anchor="end" fill="#cbd5e1" font-size="15">{USERNAME}</text>
    <path d="M24 56h452" stroke="#35435a"/>
{columns_svg}
    <path d="M24 140h452" stroke="#35435a"/>
    <text x="24" y="161" fill="#a5b4c5" font-size="13">Weekly league</text>
    <text x="24" y="185" fill="#f1f5f9" font-size="17" font-weight="700">{league}</text>
    <text x="24" y="204" fill="#a5b4c5" font-size="12">Sign-in required for position</text>
    <text x="260" y="161" fill="#a5b4c5" font-size="13">India monthly rank</text>
    <text x="260" y="185" fill="#f1f5f9" font-size="17" font-weight="700">{india_rank}</text>
    <text x="260" y="204" fill="#a5b4c5" font-size="12">{india_note}</text>
  </g>
</svg>
"""


def fetch_json(url):
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def main():
    card = render_card(fetch_json(PROFILE_API), fetch_json(INDIA_MONTHLY_API))
    CARD_PATH.write_text(card, encoding="utf-8")


if __name__ == "__main__":
    main()
