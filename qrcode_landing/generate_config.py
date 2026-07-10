"""从环境注册表读取配置并生成 config.js。

用法：
  python generate_config.py            # 默认 dev
  python generate_config.py --env prod
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from shared.env_registry import get_env


def main():
    env = 'dev'
    args = sys.argv[1:]
    if '--env' in args:
        i = args.index('--env')
        env = args[i + 1] if i + 1 < len(args) else env

    env_entry = get_env(env)
    # config_file 相对于 admin/_data/；output_dir 相对于 py-test 项目根
    config_path = Path(__file__).parent / 'admin' / '_data' / env_entry['config_file']
    output_dir = Path(__file__).parent.parent / env_entry['output_dir']

    with open(config_path, 'r', encoding='utf-8') as f:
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
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / 'config.js'
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(js)
    print(f'Done [{env}]: products:', len(config.get('products', [])),
          'size:', len(js), 'bytes', '->', out_path)


if __name__ == '__main__':
    main()
