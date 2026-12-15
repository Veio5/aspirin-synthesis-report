import sys,json,pathlib
from aizynthfinder.aizynthfinder import AiZynthFinder
a=AiZynthFinder(configfile=sys.argv[1])
a.expansion_policy.select('uspto')
a.filter_policy.select('uspto')
a.stock.select('zinc')
a.config.search.time_limit=60
a.config.search.iteration_limit=50
a.target_smiles=sys.argv[2]
a.tree_search()
a.build_routes()
json.dump(a.routes.dicts,open('results/routes.json','w'),default=str)
print(a.extract_statistics())
pathlib.Path('results/stats.txt').write_text(str(a.extract_statistics()))
