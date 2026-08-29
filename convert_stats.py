from pathlib import Path
import csv

input_path = Path(r"c:\Users\rrrad\OneDrive - Education Vaud\Documents\coding\qpdm\stats.txt")
output_path = input_path.with_suffix('.csv')

text = input_path.read_text(encoding='utf-8')
lines = [line.strip() for line in text.splitlines() if line.strip()]

rows = []
for i in range(1, len(lines), 3):
    if i + 2 < len(lines):
        rows.append([lines[i], lines[i + 1], lines[i + 2]])

with output_path.open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['Pays', '% Correct', 'Votre %'])
    writer.writerows(rows)

print(output_path)
print(len(rows))
