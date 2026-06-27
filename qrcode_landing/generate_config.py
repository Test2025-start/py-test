import json, re, sys

with open('admin/_data/current_config_dev.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

def fix_path(path):
    if not path or not isinstance(path, str):
        return path
    match = re.search(r'[/\\]([^/\\]+\.[a-zA-Z]+)$', path)
    if match:
        return 'assets/images/' + match.group(1)
    return path

def fix_paths(obj):
    if isinstance(obj, dict):
        return {k: fix_paths(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [fix_paths(item) for item in obj]
    elif isinstance(obj, str):
        return fix_path(obj)
    return obj

config = fix_paths(config)
js = 'window.SITE_CONFIG = ' + json.dumps(config, ensure_ascii=False, indent=2) + ';'
with open('output/test_site/config.js', 'w', encoding='utf-8') as f:
    f.write(js)
print('Done, products:', len(config.get('products', [])), 'size:', len(js), 'bytes')
