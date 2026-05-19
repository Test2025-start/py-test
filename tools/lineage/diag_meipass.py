#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""诊断 _MEIPASS 中的文件结构"""

import os
import sys

frozen = getattr(sys, "frozen", False)
meipass = getattr(sys, "_MEIPASS", None)

print(f"frozen={frozen}")
print(f"_MEIPASS={meipass}")

if meipass and os.path.isdir(meipass):
    print("\n=== _MEIPASS root ===")
    for item in os.listdir(meipass):
        full = os.path.join(meipass, item)
        if os.path.isdir(full):
            print(f"  [DIR]  {item}/")
            try:
                for sub in os.listdir(full)[:20]:
                    subfull = os.path.join(full, sub)
                    if os.path.isdir(subfull):
                        print(f"         [DIR]  {sub}/")
                    else:
                        print(f"         {sub}")
            except:
                pass
        else:
            print(f"  {item}")
    
    # 检查 lineage_web_app.py 的可能位置
    candidates = [
        os.path.join(meipass, "tools", "lineage", "lineage_web_app.py"),
        os.path.join(meipass, "lineage_web_app.py"),
        os.path.join(meipass, "tools", "lineage"),
    ]
    print("\n=== 关键文件检查 ===")
    for c in candidates:
        exists = os.path.exists(c)
        print(f"  {'OK' if exists else 'MISSING'}: {c}")
else:
    print("Not frozen or no MEIPASS")

input("\n按回车退出...")
