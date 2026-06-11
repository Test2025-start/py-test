"""
生成高清珠宝产品占位图 — 用SVG模拟奢侈品牌风格的珠宝图片
输出到 qrcode_landing/assets/dev_images/
"""
import os
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent.parent / "assets" / "dev_images"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def svg_to_png_like(name: str, width: int, height: int, svg_content: str):
    """保存为 .svg 文件（浏览器可渲染）"""
    path = OUTPUT_DIR / name
    path.write_text(svg_content, encoding="utf-8")
    print(f"  ✅ {name}")
    return str(path)

def generate_all():
    print("🎨 生成奢侈珠宝品牌图片...\n")

    # ====== 1. Hero 背景图 ======
    hero_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#1a1a2e;stop-opacity:1"/>
      <stop offset="50%" style="stop-color:#16213e;stop-opacity:1"/>
      <stop offset="100%" style="stop-color:#0f3460;stop-opacity:1"/>
    </linearGradient>
    <radialGradient id="glow1" cx="30%" cy="40%" r="50%">
      <stop offset="0%" style="stop-color:#e2b04a;stop-opacity:0.15"/>
      <stop offset="100%" style="stop-color:#e2b04a;stop-opacity:0"/>
    </radialGradient>
    <radialGradient id="glow2" cx="70%" cy="60%" r="40%">
      <stop offset="0%" style="stop-color:#c9a96e;stop-opacity:0.1"/>
      <stop offset="100%" style="stop-color:#c9a96e;stop-opacity:0"/>
    </radialGradient>
    <linearGradient id="gold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#f0d78c"/>
      <stop offset="30%" style="stop-color:#e2b04a"/>
      <stop offset="50%" style="stop-color:#f7e8b0"/>
      <stop offset="70%" style="stop-color:#d4a017"/>
      <stop offset="100%" style="stop-color:#c9970a"/>
    </linearGradient>
    <linearGradient id="goldLight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:#f7e8b0"/>
      <stop offset="100%" style="stop-color:#e2b04a"/>
    </linearGradient>
    <linearGradient id="silver" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#e8e8e8"/>
      <stop offset="40%" style="stop-color:#b8b8b8"/>
      <stop offset="60%" style="stop-color:#e0e0e0"/>
      <stop offset="100%" style="stop-color:#8a8a8a"/>
    </linearGradient>
    <linearGradient id="roseGold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#f2c4c4"/>
      <stop offset="40%" style="stop-color:#e8a0a0"/>
      <stop offset="60%" style="stop-color:#f0cece"/>
      <stop offset="100%" style="stop-color:#c97c7c"/>
    </linearGradient>
    <radialGradient id="gem1" cx="50%" cy="40%" r="50%">
      <stop offset="0%" style="stop-color:#e8c8ff"/>
      <stop offset="40%" style="stop-color:#9b59b6"/>
      <stop offset="100%" style="stop-color:#4a154b"/>
    </radialGradient>
    <radialGradient id="gem2" cx="50%" cy="40%" r="50%">
      <stop offset="0%" style="stop-color:#ffe0e0"/>
      <stop offset="40%" style="stop-color:#e74c3c"/>
      <stop offset="100%" style="stop-color:#7b1113"/>
    </radialGradient>
    <radialGradient id="gem3" cx="50%" cy="40%" r="50%">
      <stop offset="0%" style="stop-color:#d4f0ff"/>
      <stop offset="40%" style="stop-color:#3498db"/>
      <stop offset="100%" style="stop-color:#0a2463"/>
    </radialGradient>
    <radialGradient id="gem4" cx="50%" cy="40%" r="50%">
      <stop offset="0%" style="stop-color:#e8ffe0"/>
      <stop offset="40%" style="stop-color:#2ecc71"/>
      <stop offset="100%" style="stop-color:#0b3d0b"/>
    </radialGradient>
    <radialGradient id="pearl" cx="40%" cy="35%" r="55%">
      <stop offset="0%" style="stop-color:#ffffff"/>
      <stop offset="30%" style="stop-color:#f5f0f0"/>
      <stop offset="60%" style="stop-color:#e8ddd5"/>
      <stop offset="80%" style="stop-color:#d4c5b9"/>
      <stop offset="100%" style="stop-color:#b8a99a"/>
    </radialGradient>
    <radialGradient id="diamond" cx="40%" cy="35%" r="55%">
      <stop offset="0%" style="stop-color:#ffffff"/>
      <stop offset="25%" style="stop-color:#f0f4ff"/>
      <stop offset="50%" style="stop-color:#d4e4ff"/>
      <stop offset="75%" style="stop-color:#a0c0e8"/>
      <stop offset="100%" style="stop-color:#6080a0"/>
    </radialGradient>
    <filter id="shadow">
      <feDropShadow dx="0" dy="4" stdDeviation="8" flood-color="#000" flood-opacity="0.3"/>
    </filter>
    <filter id="glow">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <!-- 背景 -->
  <rect width="1920" height="1080" fill="url(#bg)"/>
  <rect width="1920" height="1080" fill="url(#glow1)"/>
  <rect width="1920" height="1080" fill="url(#glow2)"/>
  <!-- 星光装饰 -->
  <circle cx="200" cy="150" r="1.5" fill="#f0d78c" opacity="0.6"><animate attributeName="opacity" values="0.2;0.8;0.2" dur="3s" repeatCount="indefinite"/></circle>
  <circle cx="450" cy="300" r="1" fill="#f7e8b0" opacity="0.4"><animate attributeName="opacity" values="0.1;0.6;0.1" dur="2.5s" repeatCount="indefinite"/></circle>
  <circle cx="800" cy="120" r="1.5" fill="#e2b04a" opacity="0.5"><animate attributeName="opacity" values="0.3;0.9;0.3" dur="4s" repeatCount="indefinite"/></circle>
  <circle cx="1200" cy="200" r="1" fill="#f0d78c" opacity="0.3"><animate attributeName="opacity" values="0.1;0.7;0.1" dur="3.5s" repeatCount="indefinite"/></circle>
  <circle cx="1600" cy="180" r="1.5" fill="#f7e8b0" opacity="0.4"><animate attributeName="opacity" values="0.2;0.6;0.2" dur="2.8s" repeatCount="indefinite"/></circle>
  <circle cx="1700" cy="500" r="1" fill="#e2b04a" opacity="0.3"><animate attributeName="opacity" values="0.1;0.5;0.1" dur="3.2s" repeatCount="indefinite"/></circle>
  <circle cx="300" cy="700" r="1.5" fill="#f0d78c" opacity="0.3"><animate attributeName="opacity" values="0.2;0.7;0.2" dur="3.7s" repeatCount="indefinite"/></circle>
  <circle cx="1000" cy="850" r="1" fill="#f7e8b0" opacity="0.4"><animate attributeName="opacity" values="0.1;0.5;0.1" dur="2.6s" repeatCount="indefinite"/></circle>
  <!-- 中央珠宝链装饰 (简化版) -->
  <g transform="translate(960,540)" filter="url(#shadow)">
    <!-- 链条 -->
    <path d="M-120,-80 C-60,-120 60,-120 120,-80" fill="none" stroke="url(#gold)" stroke-width="2.5" stroke-linecap="round"/>
    <path d="M-140,-50 C-70,-90 70,-90 140,-50" fill="none" stroke="url(#goldLight)" stroke-width="1.5" stroke-linecap="round" opacity="0.6"/>
    <!-- 主吊坠 - 菱形宝石 -->
    <g transform="translate(0,20)" filter="url(#glow)">
      <polygon points="0,-85 35,-45 0,-5 -35,-45" fill="url(#gold)" opacity="0.3"/>
      <polygon points="0,-75 30,-40 0,-5 -30,-40" fill="url(#diamond)" stroke="url(#gold)" stroke-width="1.5"/>
      <circle cx="0" cy="-45" r="4" fill="url(#goldLight)"/>
    </g>
    <!-- 两侧小坠 -->
    <g transform="translate(-80,50)">
      <circle cx="0" cy="0" r="12" fill="url(#gold)" opacity="0.2"/>
      <circle cx="0" cy="0" r="9" fill="url(#pearl)" stroke="url(#gold)" stroke-width="1"/>
      <circle cx="0" cy="-4" r="2" fill="white" opacity="0.7"/>
    </g>
    <g transform="translate(80,50)">
      <circle cx="0" cy="0" r="12" fill="url(#gold)" opacity="0.2"/>
      <circle cx="0" cy="0" r="9" fill="url(#pearl)" stroke="url(#gold)" stroke-width="1"/>
      <circle cx="0" cy="-4" r="2" fill="white" opacity="0.7"/>
    </g>
  </g>
</svg>'''
    svg_to_png_like("hero.svg", 1920, 1080, hero_svg)

    # ====== 2. 产品图 - 珍珠项链 ======
    for i, (product_name, colors, gem_type) in enumerate([
        ("pearl_necklace", ["#f5f0f0", "#e8ddd5", "#d4c5b9"], "pearl"),
        ("diamond_ring", ["#f0f4ff", "#d4e4ff", "#a0c0e8"], "diamond"),
        ("gold_bracelet", ["#f7e8b0", "#e2b04a", "#c9970a"], "gold"),
        ("sapphire_pendant", ["#d4f0ff", "#3498db", "#0a2463"], "sapphire"),
        ("ruby_earrings", ["#ffe0e0", "#e74c3c", "#7b1113"], "ruby"),
        ("amethyst_necklace", ["#e8c8ff", "#9b59b6", "#4a154b"], "amethyst"),
        ("rose_gold_ring", ["#f2c4c4", "#e8a0a0", "#c97c7c"], "rose_gold"),
        ("crystal_bracelet", ["#ffffff", "#d4e4ff", "#b0c4de"], "crystal"),
    ]):
        product_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="0 0 600 600">
  <defs>
    <linearGradient id="surface" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:#faf8f5;stop-opacity:1"/>
      <stop offset="100%" style="stop-color:#ede8e0;stop-opacity:1"/>
    </linearGradient>
    <radialGradient id="spotlight" cx="50%" cy="30%" r="60%">
      <stop offset="0%" style="stop-color:#ffffff;stop-opacity:0.9"/>
      <stop offset="100%" style="stop-color:#ffffff;stop-opacity:0"/>
    </radialGradient>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#f0d78c"/>
      <stop offset="30%" style="stop-color:#e2b04a"/>
      <stop offset="50%" style="stop-color:#f7e8b0"/>
      <stop offset="70%" style="stop-color:#d4a017"/>
      <stop offset="100%" style="stop-color:#c9970a"/>
    </linearGradient>
    <linearGradient id="goldGrad2" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#c9970a"/>
      <stop offset="50%" style="stop-color:#f7e8b0"/>
      <stop offset="100%" style="stop-color:#e2b04a"/>
    </linearGradient>
    <radialGradient id="pearlGrad" cx="40%" cy="35%" r="55%">
      <stop offset="0%" style="stop-color:#ffffff"/>
      <stop offset="30%" style="stop-color:#f8f5f0"/>
      <stop offset="60%" style="stop-color:#e8ddd5"/>
      <stop offset="80%" style="stop-color:#d4c5b9"/>
      <stop offset="100%" style="stop-color:#b8a99a"/>
    </radialGradient>
    <radialGradient id="diamondGrad" cx="40%" cy="35%" r="55%">
      <stop offset="0%" style="stop-color:#ffffff"/>
      <stop offset="25%" style="stop-color:#f0f4ff"/>
      <stop offset="50%" style="stop-color:#d4e4ff"/>
      <stop offset="75%" style="stop-color:#a0c0e8"/>
      <stop offset="100%" style="stop-color:#6080a0"/>
    </radialGradient>
    <radialGradient id="sapphireGrad" cx="45%" cy="35%" r="50%">
      <stop offset="0%" style="stop-color:#d4f0ff"/>
      <stop offset="35%" style="stop-color:#3498db"/>
      <stop offset="100%" style="stop-color:#0a2463"/>
    </radialGradient>
    <radialGradient id="rubyGrad" cx="45%" cy="35%" r="50%">
      <stop offset="0%" style="stop-color:#ffe0e0"/>
      <stop offset="35%" style="stop-color:#e74c3c"/>
      <stop offset="100%" style="stop-color:#7b1113"/>
    </radialGradient>
    <radialGradient id="amethystGrad" cx="45%" cy="35%" r="50%">
      <stop offset="0%" style="stop-color:#e8c8ff"/>
      <stop offset="35%" style="stop-color:#9b59b6"/>
      <stop offset="100%" style="stop-color:#4a154b"/>
    </radialGradient>
    <linearGradient id="roseGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#f2c4c4"/>
      <stop offset="40%" style="stop-color:#e8a0a0"/>
      <stop offset="60%" style="stop-color:#f0cece"/>
      <stop offset="100%" style="stop-color:#c97c7c"/>
    </linearGradient>
    <filter id="shadow"><feDropShadow dx="0" dy="3" stdDeviation="6" flood-color="#000" flood-opacity="0.15"/></filter>
    <filter id="softGlow">
      <feGaussianBlur stdDeviation="2" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <!-- 背景 -->
  <rect width="600" height="600" fill="url(#surface)"/>
  <rect width="600" height="600" fill="url(#spotlight)"/>
'''
        if gem_type == "pearl":
            product_svg += '''
  <!-- 珍珠项链 -->
  <g transform="translate(300,280)" filter="url(#shadow)">
    <!-- 链条弧线 -->
    <path d="M-180,-20 C-140,-100 140,-100 180,-20" fill="none" stroke="url(#goldGrad)" stroke-width="2" stroke-dasharray="8,6"/>
    <path d="M-170,-10 C-130,-80 130,-80 170,-10" fill="none" stroke="url(#goldGrad2)" stroke-width="1.2" opacity="0.6"/>
    <!-- 珍珠排列 -->
    ''' + ''.join(f'<circle cx="{x}" cy="{cy}" r="8" fill="url(#pearlGrad)" stroke="url(#goldGrad)" stroke-width="0.5"/><circle cx="{x}" cy="{cy-3}" r="2.5" fill="white" opacity="0.6"/>' for x, cy in [
        (-140,-15), (-110,-45), (-80,-65), (-50,-80), (-20,-88), (20,-88), (50,-80), (80,-65), (110,-45), (140,-15)
    ]) + '''
    <!-- 中心大珍珠吊坠 -->
    <g transform="translate(0,20)" filter="url(#softGlow)">
      <ellipse cx="0" cy="0" rx="16" ry="20" fill="url(#pearlGrad)" stroke="url(#goldGrad)" stroke-width="1.5"/>
      <ellipse cx="-5" cy="-6" rx="5" ry="4" fill="white" opacity="0.5"/>
      <!-- 顶部连接装饰 -->
      <path d="M-4,-22 L4,-22 L3,-18 L-3,-18 Z" fill="url(#goldGrad)"/>
    </g>
  </g>
'''
        elif gem_type == "diamond":
            product_svg += '''
  <!-- 钻戒 -->
  <g transform="translate(300,260)" filter="url(#shadow)">
    <!-- 戒环 -->
    <ellipse cx="0" cy="60" rx="55" ry="65" fill="none" stroke="url(#goldGrad)" stroke-width="5" stroke-linecap="round"/>
    <ellipse cx="0" cy="60" rx="55" ry="65" fill="none" stroke="url(#goldGrad2)" stroke-width="2" stroke-linecap="round" opacity="0.5"/>
    <!-- 戒托 -->
    <path d="M-12,-10 L12,-10 L8,30 L-8,30 Z" fill="url(#goldGrad)"/>
    <path d="M-6,30 L-8,55 M6,30 L8,55" stroke="url(#goldGrad)" stroke-width="2.5"/>
    <!-- 主钻石 -->
    <g transform="translate(0,-15)" filter="url(#softGlow)">
      <polygon points="0,-35 18,-10 0,15 -18,-10" fill="url(#diamondGrad)" stroke="url(#goldGrad)" stroke-width="1"/>
      <polygon points="0,-30 14,-8 0,10 -14,-8" fill="white" opacity="0.3"/>
      <polygon points="0,-10 8,-2 0,5 -8,-2" fill="url(#goldGrad)" opacity="0.5"/>
    </g>
    <!-- 副钻 -->
    <circle cx="-30" cy="-5" r="4" fill="url(#diamondGrad)" stroke="url(#goldGrad)" stroke-width="0.8"/>
    <circle cx="30" cy="-5" r="4" fill="url(#diamondGrad)" stroke="url(#goldGrad)" stroke-width="0.8"/>
  </g>
'''
        elif gem_type == "gold":
            product_svg += '''
  <!-- 金手镯 -->
  <g transform="translate(300,280)" filter="url(#shadow)">
    <!-- 手镯主体 -->
    <ellipse cx="0" cy="0" rx="110" ry="80" fill="none" stroke="url(#goldGrad)" stroke-width="12" stroke-linecap="round"/>
    <ellipse cx="0" cy="0" rx="110" ry="80" fill="none" stroke="url(#goldGrad2)" stroke-width="4" opacity="0.5" stroke-linecap="round"/>
    <ellipse cx="0" cy="0" rx="102" ry="72" fill="none" stroke="#f0d78c" stroke-width="1" opacity="0.4"/>
    <!-- 装饰节点 -->
    <circle cx="0" cy="-80" r="8" fill="url(#goldGrad)" filter="url(#softGlow)"/>
    <circle cx="0" cy="80" r="8" fill="url(#goldGrad)" filter="url(#softGlow)"/>
    <circle cx="110" cy="0" r="8" fill="url(#goldGrad)" filter="url(#softGlow)"/>
    <circle cx="-110" cy="0" r="8" fill="url(#goldGrad)" filter="url(#softGlow)"/>
    <!-- 镶嵌宝石 -->
    <circle cx="0" cy="-80" r="5" fill="url(#diamondGrad)"/>
    <circle cx="0" cy="80" r="5" fill="url(#sapphireGrad)"/>
    <circle cx="110" cy="0" r="5" fill="url(#rubyGrad)"/>
    <circle cx="-110" cy="0" r="5" fill="url(#amethystGrad)"/>
  </g>
'''
        elif gem_type == "sapphire":
            product_svg += '''
  <!-- 蓝宝石吊坠 -->
  <g transform="translate(300,270)" filter="url(#shadow)">
    <!-- 链条 -->
    <path d="M-80,-70 C-40,-120 40,-120 80,-70" fill="none" stroke="url(#goldGrad)" stroke-width="2.5"/>
    <path d="M-70,-60 C-35,-100 35,-100 70,-60" fill="none" stroke="url(#goldGrad2)" stroke-width="1.2" opacity="0.6"/>
    <!-- 吊坠底座 -->
    <g transform="translate(0,5)">
      <polygon points="0,-45 28,-25 0,30 -28,-25" fill="url(#goldGrad)"/>
      <polygon points="0,-38 22,-22 0,22 -22,-22" fill="url(#sapphireGrad)" stroke="url(#goldGrad2)" stroke-width="1"/>
      <polygon points="-5,-15 10,-8 0,5 -12,-10" fill="white" opacity="0.15"/>
      <circle cx="0" cy="-32" r="3" fill="white" opacity="0.6"/>
    </g>
    <!-- 链端装饰 -->
    <circle cx="0" cy="-60" r="4" fill="url(#goldGrad)" filter="url(#softGlow)"/>
  </g>
'''
        elif gem_type == "ruby":
            product_svg += '''
  <!-- 红宝石耳环一对 -->
  <g transform="translate(300,280)" filter="url(#shadow)">
    <!-- 左耳环 -->
    <g transform="translate(-80,0)">
      <path d="M0,-50 L0,0" stroke="url(#goldGrad)" stroke-width="1.5"/>
      <circle cx="0" cy="-50" r="5" fill="url(#goldGrad)"/>
      <ellipse cx="0" cy="10" rx="15" ry="20" fill="url(#rubyGrad)" stroke="url(#goldGrad)" stroke-width="1.5"/>
      <ellipse cx="-4" cy="3" rx="5" ry="3" fill="white" opacity="0.25" transform="rotate(-20)"/>
    </g>
    <!-- 右耳环 -->
    <g transform="translate(80,0)">
      <path d="M0,-50 L0,0" stroke="url(#goldGrad)" stroke-width="1.5"/>
      <circle cx="0" cy="-50" r="5" fill="url(#goldGrad)"/>
      <ellipse cx="0" cy="10" rx="15" ry="20" fill="url(#rubyGrad)" stroke="url(#goldGrad)" stroke-width="1.5"/>
      <ellipse cx="-4" cy="3" rx="5" ry="3" fill="white" opacity="0.25" transform="rotate(-20)"/>
    </g>
  </g>
'''
        elif gem_type == "amethyst":
            product_svg += '''
  <!-- 紫水晶项链 -->
  <g transform="translate(300,275)" filter="url(#shadow)">
    <!-- 细链 -->
    <path d="M-160,-30 C-120,-100 120,-100 160,-30" fill="none" stroke="url(#roseGrad)" stroke-width="1.8" stroke-dasharray="6,5"/>
    <!-- 小水晶排列 -->
    ''' + ''.join(f'<ellipse cx="{x}" cy="{cy}" rx="5" ry="zkb" fill="url(#amethystGrad)" stroke="url(#roseGrad)" stroke-width="0.5"/>'.replace('zkb',str(kb)) for x,cy,kb in [
        (-140,-20,7), (-110,-50,7), (-80,-70,8), (-50,-82,8), (-20,-88,8), (20,-88,8), (50,-82,8), (80,-70,8), (110,-50,7), (140,-20,7)
    ]) + '''
    <!-- 中心大水晶 -->
    <g transform="translate(0,10)" filter="url(#softGlow)">
      <polygon points="0,-45 20,-15 0,20 -20,-15" fill="url(#amethystGrad)" stroke="url(#roseGrad)" stroke-width="1.5"/>
      <polygon points="0,-38 14,-14 0,12 -14,-14" fill="white" opacity="0.2"/>
      <polygon points="-4,-10 6,-4 0,5 -8,-6" fill="white" opacity="0.1"/>
    </g>
  </g>
'''
        elif gem_type == "rose_gold":
            product_svg += '''
  <!-- 玫瑰金戒指 -->
  <g transform="translate(300,250)" filter="url(#shadow)">
    <!-- 玫瑰金戒环 -->
    <ellipse cx="0" cy="55" rx="50" ry="60" fill="none" stroke="url(#roseGrad)" stroke-width="6" stroke-linecap="round"/>
    <ellipse cx="0" cy="53" rx="46" ry="56" fill="none" stroke="#f0cece" stroke-width="1" opacity="0.5"/>
    <!-- 花形镶嵌 -->
    <g transform="translate(0,-15)">
      <!-- 花瓣 -->
      <ellipse cx="0" cy="-18" rx="10" ry="14" fill="url(#roseGrad)" opacity="0.7"/>
      <ellipse cx="16" cy="-6" rx="10" ry="14" fill="url(#roseGrad)" opacity="0.7" transform="rotate(72)"/>
      <ellipse cx="10" cy="14" rx="10" ry="14" fill="url(#roseGrad)" opacity="0.7" transform="rotate(144)"/>
      <ellipse cx="-10" cy="14" rx="10" ry="14" fill="url(#roseGrad)" opacity="0.7" transform="rotate(216)"/>
      <ellipse cx="-16" cy="-6" rx="10" ry="14" fill="url(#roseGrad)" opacity="0.7" transform="rotate(288)"/>
      <!-- 中心钻石 -->
      <circle cx="0" cy="0" r="9" fill="url(#diamondGrad)" stroke="url(#roseGrad)" stroke-width="1"/>
      <circle cx="-3" cy="-3" r="3" fill="white" opacity="0.4"/>
    </g>
  </g>
'''
        elif gem_type == "crystal":
            product_svg += '''
  <!-- 水晶手链 -->
  <g transform="translate(300,280)" filter="url(#shadow)">
    <!-- 链身 -->
    <path d="M-150,0 C-100,-60 100,-60 150,0" fill="none" stroke="url(#goldGrad)" stroke-width="1.5"/>
    <path d="M-150,5 C-100,-40 100,-40 150,5" fill="none" stroke="url(#goldGrad2)" stroke-width="1" opacity="0.5"/>
    <!-- 水晶珠排列 -->
    ''' + ''.join(f'<circle cx="{x}" cy="{cy}" r="9" fill="url(#diamondGrad)" stroke="url(#goldGrad)" stroke-width="1"/><circle cx="{x-2}" cy="{cy-3}" r="3" fill="white" opacity="0.4"/>' for x,cy in [
        (-130,-25),(-110,-45),(-90,-60),(-70,-68),(-45,-71),(-20,-69),(5,-65),(30,-55),(55,-41),(80,-27),(105,-15),(130,-7)
    ]) + '''
    <!-- 搭扣 -->
    <rect x="-160" y="-5" width="12" height="10" rx="3" fill="url(#goldGrad)"/>
    <rect x="148" y="-5" width="12" height="10" rx="3" fill="url(#goldGrad)"/>
  </g>
'''
        product_svg += '''
  <!-- 品牌水印 -->
  <text x="300" y="560" text-anchor="middle" font-family="Georgia,serif" font-size="14" fill="#d4c5b9" letter-spacing="8" opacity="0.6">LUXE JEWELRY</text>
</svg>'''
        svg_to_png_like(f"product_{i+1:02d}_{product_name}.svg", 600, 600, product_svg)

    # ====== 3. About 图 ======
    about_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#1a1a2e;stop-opacity:1"/>
      <stop offset="100%" style="stop-color:#2d2d44;stop-opacity:1"/>
    </linearGradient>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#f0d78c"/>
      <stop offset="30%" style="stop-color:#e2b04a"/>
      <stop offset="50%" style="stop-color:#f7e8b0"/>
      <stop offset="70%" style="stop-color:#d4a017"/>
      <stop offset="100%" style="stop-color:#c9970a"/>
    </linearGradient>
    <radialGradient id="spotlight" cx="50%" cy="40%" r="50%">
      <stop offset="0%" style="stop-color:#ffffff;stop-opacity:0.15"/>
      <stop offset="100%" style="stop-color:#ffffff;stop-opacity:0"/>
    </radialGradient>
    <filter id="glow">
      <feGaussianBlur stdDeviation="2" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect width="800" height="600" fill="url(#bg)"/>
  <rect width="800" height="600" fill="url(#spotlight)"/>
  <!-- 工作台 -->
  <g transform="translate(400,500)">
    <rect x="-300" y="-80" width="600" height="80" rx="4" fill="#2a1f14" stroke="url(#goldGrad)" stroke-width="1"/>
    <rect x="-295" y="-78" width="590" height="76" rx="2" fill="#1a1008" opacity="0.6"/>
    <!-- 珠宝手作工具 -->
    <line x1="-200" y1="-40" x2="-200" y2="-10" stroke="url(#goldGrad)" stroke-width="2"/>
    <circle cx="-200" cy="-45" r="6" fill="url(#goldGrad)" filter="url(#glow)"/>
    <line x1="-100" y1="-50" x2="-100" y2="-10" stroke="url(#goldGrad)" stroke-width="1.5"/>
    <circle cx="-100" cy="-55" r="4" fill="url(#goldGrad)"/>
    <!-- 项链半成品 -->
    <path d="M50,-60 C100,-100 180,-100 230,-60" fill="none" stroke="url(#goldGrad)" stroke-width="2.5"/>
    <circle cx="140" cy="-78" r="12" fill="url(#goldGrad)" opacity="0.3"/>
    <circle cx="140" cy="-78" r="8" fill="white" opacity="0.4" filter="url(#glow)"/>
    <circle cx="100" cy="-70" r="5" fill="url(#goldGrad)" opacity="0.2"/>
    <circle cx="180" cy="-70" r="5" fill="url(#goldGrad)" opacity="0.2"/>
  </g>
  <!-- 文字装饰 -->
  <text x="400" y="180" text-anchor="middle" font-family="Georgia,serif" font-size="42" fill="url(#goldGrad)" letter-spacing="12" filter="url(#glow)">CRAFTED</text>
  <text x="400" y="230" text-anchor="middle" font-family="Georgia,serif" font-size="18" fill="#d4c5b9" letter-spacing="6">WITH PASSION &amp; PRECISION</text>
  <!-- 底线 -->
  <line x1="320" y1="260" x2="480" y2="260" stroke="url(#goldGrad)" stroke-width="1" opacity="0.5"/>
</svg>'''
    svg_to_png_like("about.svg", 800, 600, about_svg)

    # ====== 4. Logo ======
    logo_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="60" viewBox="0 0 200 60">
  <defs>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#f0d78c"/>
      <stop offset="50%" style="stop-color:#f7e8b0"/>
      <stop offset="100%" style="stop-color:#d4a017"/>
    </linearGradient>
  </defs>
  <!-- 钻石图标 -->
  <g transform="translate(40,30)">
    <polygon points="0,-22 16,0 0,22 -16,0" fill="none" stroke="url(#goldGrad)" stroke-width="1.5"/>
    <polygon points="0,-16 10,0 0,16 -10,0" fill="url(#goldGrad)" opacity="0.3"/>
    <polygon points="0,-4 4,0 0,4 -4,0" fill="url(#goldGrad)"/>
  </g>
  <text x="80" y="26" font-family="Georgia,serif" font-size="22" fill="url(#goldGrad)" letter-spacing="8">LUXE</text>
  <text x="82" y="44" font-family="Georgia,serif" font-size="10" fill="#d4c5b9" letter-spacing="4">JEWELRY COLLECTION</text>
</svg>'''
    svg_to_png_like("logo.svg", 200, 60, logo_svg)

    # ====== 5. Favicon ======
    favicon_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">
  <defs>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#f0d78c"/>
      <stop offset="100%" style="stop-color:#d4a017"/>
    </linearGradient>
  </defs>
  <polygon points="16,2 24,16 16,30 8,16" fill="url(#goldGrad)" stroke="#c9970a" stroke-width="0.5"/>
  <polygon points="16,10 19,16 16,22 13,16" fill="white" opacity="0.3"/>
</svg>'''
    svg_to_png_like("favicon.svg", 32, 32, favicon_svg)

    print(f"\n✅ 所有图片已生成到: {OUTPUT_DIR}")

if __name__ == "__main__":
    generate_all()
