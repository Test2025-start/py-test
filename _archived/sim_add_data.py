"""模拟 PyInstaller --add-data 的行为"""
import os
import shutil
import tempfile

tmp = tempfile.mkdtemp()
print('Temp dir (simulating _MEIPASS):', tmp)

# 模拟: --add-data=tools/lineage;tools/lineage
# 意思是: 复制 tools/lineage/* 到 _MEIPASS/tools/lineage/*
src = r'd:\599663\tylaChoi\py-test\tools\lineage'
dst = os.path.join(tmp, 'tools', 'lineage')
os.makedirs(dst, exist_ok=True)

for f in os.listdir(src):
    s = os.path.join(src, f)
    d = os.path.join(dst, f)
    if os.path.isfile(s):
        shutil.copy2(s, d)
        print(f'  Copied: {f}')

# 验证目标路径
target = os.path.join(tmp, 'tools', 'lineage', 'lineage_web_app.py')
print(f'\nTarget: {target}')
print(f'Exists: {os.path.exists(target)}')

# 列出完整结构
print('\n=== Simulated _MEIPASS structure ===')
for root, dirs, files in os.walk(tmp):
    level = root.replace(tmp, '').count(os.sep)
    indent = '  ' * level
    print(f'{indent}{os.path.basename(root)}/')
    subindent = '  ' * (level + 1)
    for file in files:
        print(f'{subindent}{file}')

shutil.rmtree(tmp)
print('\nDone.')
