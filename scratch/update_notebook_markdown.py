import json

with open('notebooks/final_submission_ready.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Update cell 0 markdown text
cell0_text = ''.join(nb['cells'][0]['source'])
cell0_text = cell0_text.replace('63.3%', '63.6%').replace('mandatory "Run the Hoop"', 'positional "Run the Hoop"')
nb['cells'][0]['source'] = [cell0_text]

with open('notebooks/final_submission_ready.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

with open('notebooks/quantifying_the_arc_combine_to_nfl.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

print('Updated both notebooks successfully!')
