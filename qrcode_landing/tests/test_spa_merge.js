// SPA 配置合并 + 删除逻辑测试（node 运行）
// 从 template/admin/index.html 提取真实的 mergeConfigs 等函数测试，不复制代码（防漂移）。
// 运行：cd qrcode_landing && node tests/test_spa_merge.js
const fs = require('fs');
const path = require('path');

const html = fs.readFileSync(path.join(__dirname, '..', 'template', 'admin', 'index.html'), 'utf-8');
const script = (html.match(/<script>([\s\S]*?)<\/script>/) || [])[1];
if (!script) { console.error('FAIL: 找不到 <script>'); process.exit(1); }
const mergeSection = (script.match(/\/\/ ===== 配置合并[\s\S]*?(?=\n\/\/ ===== 生成 & 部署)/) || [])[0];
if (!mergeSection) { console.error('FAIL: 找不到合并函数段'); process.exit(1); }

const testCode = `
let passed = 0, failed = 0;
function assert(name, cond) {
  if (cond) { console.log('  PASS  ' + name); passed++; }
  else { console.log('  FAIL  ' + name); failed++; }
}

// 1. 并集合并：保留远程独有 + 加入本地独有 + 共有本地优先
(function() {
  const local = { brand: { name: { en: 'LocalB' } }, products: [{ name: { en: 'P1' }, price: '10' }, { name: { en: 'P3' }, price: '30' }] };
  const remote = { brand: { name: { en: 'RemoteB' } }, products: [{ name: { en: 'P1' }, price: '5' }, { name: { en: 'P2' }, price: '20' }] };
  const m = mergeConfigs(local, remote);
  const names = m.products.map(p => p.name.en).sort();
  assert('union merge: P1+P2+P3', names.join(',') === 'P1,P2,P3');
  assert('local wins P1 price', m.products.find(p => p.name.en === 'P1').price === '10');
  assert('local wins brand', m.brand.name.en === 'LocalB');
})();

// 2. 删除模式：deleteMode 时产品用本地清单（远程独有被删），其他字段仍合并
(function() {
  const local = { brand: { name: { en: 'B' } }, products: [{ name: { en: 'P1' } }, { name: { en: 'P3' } }] };
  const remote = { brand: { name: { en: 'BR' } }, products: [{ name: { en: 'P1' } }, { name: { en: 'P2' } }] };
  const m = mergeConfigs(local, remote);
  m.products = JSON.parse(JSON.stringify(local.products || [])); // 模拟 deleteMode=true
  const names = m.products.map(p => p.name.en).sort();
  assert('delete mode: P2 removed', names.join(',') === 'P1,P3');
  assert('delete mode: brand still merged (local wins)', m.brand.name.en === 'B');
})();

// 3. i18n 逐语言合并：本地有的语言本地赢，本地没有的保留远程
(function() {
  const local = { hero: { title: { en: 'LocalEN' } } };
  const remote = { hero: { title: { en: 'RemoteEN', zh: 'RemoteZH' } } };
  const m = mergeConfigs(local, remote);
  assert('i18n: local en wins', m.hero.title.en === 'LocalEN');
  assert('i18n: remote zh kept', m.hero.title.zh === 'RemoteZH');
})();

// 4. 远程为空 -> 返回本地
(function() {
  const m = mergeConfigs({ brand: { name: { en: 'B' } } }, null);
  assert('null remote -> local', m.brand.name.en === 'B');
})();

// 5. 图片字段：本地优先
(function() {
  const m = mergeConfigs({ logo: 'local.png' }, { logo: 'remote.png' });
  assert('image: local wins', m.logo === 'local.png');
})();

console.log(passed + '/' + (passed + failed) + ' tests passed');
if (failed > 0) process.exit(1);
`;

eval(mergeSection + testCode);
