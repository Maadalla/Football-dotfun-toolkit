import ast

# Load player prices from prices.txt
with open("prices.txt", "r", encoding="utf-8") as f:
    prices_code = f.read()
player_prices = ast.literal_eval(prices_code.split('=', 1)[1].strip())

def normalize(name):
    return name.lower().replace(' ', '').replace('-', '').replace('ö', 'o').replace('é', 'e').replace('á', 'a').replace('ü', 'u').replace('í', 'i').replace('ã', 'a').replace('ç', 'c')

def fuzzy_match_price(player_name, prices):
    # Try exact match
    norm_name = normalize(player_name)
    for key in prices:
        if normalize(key) == norm_name:
            return prices[key]
    # Try last name match
    last_name = norm_name.split()[-1]
    for key in prices:
        if last_name == normalize(key).split()[-1]:
            return prices[key]
    # Try substring match
    for key in prices:
        if last_name in normalize(key):
            return prices[key]
    return None

def parse_sorted_file(filepath):
    players = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if ':' in line:
                name, score = line.split(':', 1)
                name = name.strip()
                try:
                    rating = float(score.strip())
                    players.append((name, rating))
                except ValueError:
                    continue
            else:
                parts = line.split()
                if len(parts) < 2:
                    continue
                name = ' '.join(parts[:-1])
                try:
                    rating = float(parts[-1])
                    players.append((name.strip(), rating))
                except ValueError:
                    continue
    return players

position_files = {
    'DEF': 'sorted/best_def_sorted.txt',
    'MID': 'sorted/best_mid_sorted.txt',
    'FWD': 'sorted/best_fwd_sorted.txt'
}

with open("players_with_price.txt", "w", encoding="utf-8") as out:
    out.write("Position,Name,Rating,Price\n")
    for position, filepath in position_files.items():
        players = parse_sorted_file(filepath)
        for name, rating in players:
            price = fuzzy_match_price(name, player_prices)
            price_str = f"{price:.3f}" if price is not None else "N/A"
            out.write(f"{position},{name},{rating},{price_str}\n")