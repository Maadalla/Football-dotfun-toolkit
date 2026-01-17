import re

def parse_sofascore_data(filename):
    """Reads the player data from a Sofascore-style text file."""
    stats_dict = {}
    try:
        with open(filename, 'r') as file:
            lines = file.readlines()
    except FileNotFoundError:
        print(f"Error: The file '{filename}' was not found.")
        return None

    # First, find the Appearances and Position
    appearances = None
    position = None
    
    for i, line in enumerate(lines):
        line = line.strip()
        if line.startswith('Appearances'):
            # The value is on the next line
            if i+1 < len(lines):
                try:
                    appearances = int(lines[i+1].strip())
                    stats_dict['Appearances'] = appearances
                except ValueError:
                    pass
        if line.startswith('Position'):
            if ':' in line:
                position = line.split(':', 1)[1].strip().upper()
                stats_dict['Position'] = position

    if appearances is None:
        print("Error: Could not find 'Appearances' in file.")
        return None
    # Remove defaulting to MID here

    # Parse all stats
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # Skip empty lines and section headers
        if not line or line in ['Attacking', 'Passing', 'Defending', 'Other (per game)', 'Cards', 'Matches']:
            i += 1
            continue
            
        # Check if this line is a key and next line is value
        if i + 1 < len(lines):
            next_line = lines[i + 1].strip()
            # Try to extract float from next_line using regex
            match = re.search(r"[-+]?\d*\.\d+|\d+", next_line)
            if match:
                value = float(match.group())
                stats_dict[line] = value
                i += 2  # Skip both lines
                continue
                
        # Check for key: value format
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip()
            value = value.strip()
            
            # Remove percentages and parenthetical notes, extract float
            match = re.search(r"[-+]?\d*\.\d+|\d+", value)
            if match:
                try:
                    stats_dict[key] = float(match.group())
                except ValueError:
                    stats_dict[key] = value
            else:
                stats_dict[key] = value
                
        i += 1
        
    return stats_dict

def calculate_fdf_points(stats, position):
    """Calculates FDF points from parsed stats."""
    if not stats:
        return 0, position
        
    appearances = stats.get('Appearances', 1)
    if appearances == 0:
        appearances = 1

    # Helper function to get per-game value
    def get_pg(key, default=0):
        if key in stats:
            return stats[key] / appearances
        return default

    # Helper function to get per-game stat directly
    def get_pg_direct(key, default=0):
        return stats.get(key, default)

    # Get all stats (convert totals to per-game where needed)
    goals_pg = get_pg('Goals', 0)
    shots_on_target_pg = get_pg_direct('Shots on target per game', 0)
    big_chances_missed_pg = get_pg('Big chances missed', 0)
    assists_pg = get_pg('Assists', 0)
    big_chances_created_pg = get_pg('Big chances created', 0)
    key_passes_pg = get_pg_direct('Key passes', 0)
    
    # Passing stats (use per-game values directly)
    acc_passes_opp_half_pg = get_pg_direct('Acc. opposition half', 0)
    acc_passes_own_half_pg = get_pg_direct('Acc. own half', 0)
    
    # Defensive stats
    clean_sheets_pg = get_pg('Clean sheets', 0)
    goals_conceded_pg = get_pg_direct('Goals conceded per game', 0)
    interceptions_pg = get_pg_direct('Interceptions', 0)
    tackles_pg = get_pg_direct('Tackles per game', 0)
    balls_recovered_pg = get_pg_direct('Balls recovered per game', 0)
    clearances_pg = get_pg_direct('Clearances', 0)
    duels_won_pg = get_pg_direct('Total duels won', 0)
    duels_lost_pg = get_pg_direct('Total duels lost', 0)
    
    # Error stats
    fouls_committed_pg = get_pg_direct('Fouls per game', 0)
    yellow_cards_pg = get_pg('Yellow', 0)
    successful_dribbles_pg = get_pg_direct('Succ. dribbles', 0)
    fouls_won_pg = get_pg_direct('Was fouled', 0)
    offsides_pg = get_pg_direct('Offsides', 0)

    # Calculate points
    points = 10  # Appearance points for starting
    
    # Attacking
    points += goals_pg * 50
    points += shots_on_target_pg * 10
    points += assists_pg * 30
    points += big_chances_created_pg * 10
    points += successful_dribbles_pg * (3 + {'FWD': 2, 'MID': 1}.get(position, 0))
    points += fouls_won_pg * 2
    
    # Passing (most important part)
    points += acc_passes_opp_half_pg * 0.75
    points += acc_passes_own_half_pg * 0.25
    
    # Defending
    points += clean_sheets_pg * {'GK': 40, 'DEF': 30, 'MID': 10}.get(position, 0)
    points += goals_conceded_pg * {'GK': -5, 'DEF': -5, 'MID': -3}.get(position, 0)
    points += interceptions_pg * 3
    points += tackles_pg * 3
    points += balls_recovered_pg * 2
    points += clearances_pg * 1
    points += duels_won_pg * 3
    points += duels_lost_pg * {'GK': -3, 'DEF': -3, 'MID': -2, 'FWD': -1}.get(position, 0)
    
    # Errors
    points += big_chances_missed_pg * (-10 + {'FWD': -5, 'MID': -3}.get(position, 0))
    points += fouls_committed_pg * -3
    points += yellow_cards_pg * -10
    points += offsides_pg * {'MID': -3, 'FWD': -3}.get(position, 0)
    
    return points, position

def main():
    filename = "my_stat.txt"
    
    stats = parse_sofascore_data(filename)
    if stats is None:
        return

    # Ask user for position
    position = input("Enter player position (DEF, MID, GK, FWD): ").strip().upper()
    if position not in ['DEF', 'MID', 'GK', 'FWD']:
        print("Invalid position. Defaulting to MID.")
        position = 'FWD'

    points, position = calculate_fdf_points(stats, position)
    
    print(f"\n--- FDF Points Calculation Results ---")
    print(f"Position: {position}")
    print(f"Appearances: {stats.get('Appearances', 0)}")
    print(f"Expected Points per game (without Win/Draw bonus): {points:.2f}")
    print(f"\nKey stats used:")
    print(f"- Accurate passes (opp half): {stats.get('Acc. opposition half', 0):.1f} per game")
    print(f"- Accurate passes (own half): {stats.get('Acc. own half', 0):.1f} per game")
    print(f"- Big chances created: {stats.get('Big chances created', 0) / stats.get('Appearances', 1):.2f} per game")
    print(f"- Tackles: {stats.get('Tackles per game', 0):.1f} per game")
    print(f"- Clean sheets: {stats.get('Clean sheets', 0) / stats.get('Appearances', 1):.2f} per game")

if __name__ == "__main__":
    main()