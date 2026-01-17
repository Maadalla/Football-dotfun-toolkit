import csv
import numpy as np

PRIZE_POOL = 100
REWARD_PERCENTS = [0.10, 0.06, 0.04, 0.02, 0.01]
SIMULATIONS = 10000

# Per-position variance (higher for FWD, lower for DEF)
pos_sigma = {"FWD": 0.40, "MID": 0.30, "DEF": 0.25, "GK": 0.20}

players = []
with open("players_with_price.txt", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        try:
            rating = float(row["Rating"])
            price = float(row["Price"]) if row["Price"] != "N/A" else None
        except ValueError:
            rating = 0
            price = None
        players.append({
            "Position": row["Position"],
            "Name": row["Name"],
            "Rating": rating,
            "Price": price,
            "FinishCounts": [0, 0, 0, 0, 0]  # For 1st to 5th
        })

results = []
ratings = np.array([p["Rating"] for p in players])
sigmas = np.array([pos_sigma.get(p["Position"], 0.30) for p in players])

for sim in range(SIMULATIONS):
    # Multiplicative lognormal noise per player
    mult = np.random.lognormal(mean=0.0, sigma=sigmas)
    sim_scores = ratings * mult
    top5_idxs = np.argsort(sim_scores)[-5:][::-1]  # Indices of top 5 (highest scores)
    for rank, idx in enumerate(top5_idxs):
        players[idx]["FinishCounts"][rank] += 1

for p in players:
    prob_top5 = sum(p["FinishCounts"]) / SIMULATIONS
    prob_ranks = [c / SIMULATIONS for c in p["FinishCounts"]]
    expected_reward = sum(PRIZE_POOL * REWARD_PERCENTS[i] * prob_ranks[i] for i in range(5))
    rentability = (expected_reward / p["Price"]) * 100 if p["Price"] else 0
    reward_per_price = (expected_reward / p["Price"]) if p["Price"] else 0
    results.append({
        "Position": p["Position"],
        "Name": p["Name"],
        "Rating": p["Rating"],
        "Price": p["Price"],
        "ProbTop5": prob_top5,
        "Prob1st": prob_ranks[0],
        "Prob2nd": prob_ranks[1],
        "Prob3rd": prob_ranks[2],
        "Prob4th": prob_ranks[3],
        "Prob5th": prob_ranks[4],
        "ExpectedReward": expected_reward,
        "Rentability": rentability,
        "RewardPerPrice": reward_per_price
    })

results.sort(key=lambda r: r["RewardPerPrice"], reverse=True)

with open("rentability_simulation_results_global.txt", "w", encoding="utf-8") as f:
    f.write("Position,Name,Rating,Price,ProbTop5,Prob1st,Prob2nd,Prob3rd,Prob4th,Prob5th,ExpectedReward,Rentability,RewardPerPrice\n")
    for r in results:
        price_str = f"{r['Price']:.3f}" if r['Price'] is not None else "N/A"
        f.write(f"{r['Position']},{r['Name']},{r['Rating']},{price_str},{r['ProbTop5']:.4f},"
                f"{r['Prob1st']:.4f},{r['Prob2nd']:.4f},{r['Prob3rd']:.4f},{r['Prob4th']:.4f},{r['Prob5th']:.4f},"
                f"{r['ExpectedReward']:.2f},{r['Rentability']:.2f},{r['RewardPerPrice']:.2f}\n")