def sort_file(input_path, output_path):
    entries = []
    with open(input_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # Split by colon or space
            if ':' in line:
                name, score = line.split(':', 1)
            else:
                parts = line.split()
                name = ' '.join(parts[:-1])
                score = parts[-1]
            try:
                score = float(score)
            except ValueError:
                continue
            entries.append((name.strip(), score))
    # Sort by score descending
    entries.sort(key=lambda x: x[1], reverse=True)
    # Write sorted output
    with open(output_path, 'w', encoding='utf-8') as f:
        for name, score in entries:
            f.write(f"{name}: {score}\n")

if __name__ == "__main__":
    files = [
        "best_mid.txt",
        "best_fwd.txt",
        "best_def.txt"
    ]
    for fname in files:
        sort_file(fname, fname.replace(".txt", "_sorted.txt"))
    print("Sorting complete.")