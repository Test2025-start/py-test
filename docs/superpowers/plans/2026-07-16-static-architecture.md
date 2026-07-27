# 纯静态架构优化 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将管理后台改造为纯静态，彻底删除 Flask 后端，部署到 Vercel CDN 加速

**Architecture:** 管理后台 `quickDeploy()` 直接调用 GitHub Content API 上传 `config.live.js`，配置单一存储在 localStorage，Vercel 提供全球 CDN 托管

**Tech Stack:** HTML/CSS/JavaScript（纯前端），GitHub Content API，ImgBB API，Vercel

## Global Constraints

- 不改动网站主站（`template/index.html`）的 UI 和功能
- 不改动管理后台现有 UI 布局和交互
- 保留所有护栏：PROD 确认门、配置大小预检（512KB）、部署后校验
- 保留环境自动识别逻辑（URL 识别 DEV/PROD）
- 保留配置合并逻辑（防多人覆盖）

---

### Task 1: 提取 `prepareDeployConfig()` 公共函数

**Files:**
- Modify: `qrcode_landing/template/admin/index.html` (第 1278-1325 行附近)

**Interfaces:**
- Consumes: `mergeConfigs()`, `mergeSummary()`, `_itemName()` (已有函数)
- Produces: `prepareDeployConfig()` 返回 `{ mergedConfig, diffMsg, deleteMode }`

- [ ] **Step 1: 在 `generateSite()` 之前添加 `prepareDeployConfig()` 函数**

在 `mergeSummary()` 函数之后（约第 1276 行）、`generateSite()` 之前插入：

```javascript
// ===== 部署配置准备（quickDeploy 和 generateSite 共用）=====
async function prepareDeployConfig(){
  const envLocked=envConfig[currentEnv]||{};
  const targetSite=envLocked.siteUrl||'';
  var diffMsg='（首次部署或无法获取远程）';
  var remoteConfig=null;
  if(targetSite){
    try{
      var rr=await fetch(targetSite+'config.live.js?t='+Date.now(),{cache:'no-store'});
      if(rr.ok){var rt=await rr.text();var rm=rt.match(/SITE_CONFIG\s*=\s*([\s\S]*?);/);if(rm){remoteConfig=JSON.parse(rm[1]);}}
    }catch(e){}
  }
  var deleteMode=false;
  if(remoteConfig){
    var lp=(currentConfig&&currentConfig.products)||[],rp=remoteConfig.products||[];
    var ln={};lp.forEach(function(p){var n=_itemName(p);if(n)ln[n]=1;});
    var remoteOnly=rp.filter(function(p){var n=_itemName(p);return n&&!ln[n];});
    if(remoteOnly.length>0){
      var rnames=remoteOnly.map(function(p){return _itemName(p);}).join(', ');
      if(confirm('线上有 '+remoteOnly.length+' 个产品你本地没有（可能是别人部署的，也可能是你删除的）：\n  '+rnames+'\n\n点「确定」= 从线上删除这些产品\n点「取消」= 保留它们（默认，防误删）')){
        deleteMode=true;
      }
    }
    var mergedConfig=mergeConfigs(currentConfig,remoteConfig);
    if(deleteMode){
      mergedConfig.products=JSON.parse(JSON.stringify(currentConfig.products||[]));
    }
    diffMsg=mergeSummary(currentConfig,remoteConfig)+(deleteMode?' | ⚠️ 将删除远程独有产品 '+remoteOnly.length+' 个':'');
    if(JSON.stringify(mergedConfig)!==JSON.stringify(currentConfig)){
      currentConfig=mergedConfig;
      saveConfig();
    }
  }else{
    diffMsg='（无法获取远程，按本地配置部署）';
  }
  return {mergedConfig:currentConfig,diffMsg:diffMsg};
}
```

- [ ] **Step 2: 修改 `generateSite()` 使用 `prepareDeployConfig()`**

将 `generateSite()` 中第 1286-1318 行（从 `// 4.4 部署前合并` 到 `diffMsg='（无法获取远程，按本地配置部署）';` 的整块）替换为：

```javascript
    // 4.4 部署前合并（使用公共函数）
    var prepResult=await prepareDeployConfig();
    var diffMsg=prepResult.diffMsg;
```

- [ ] **Step 3: 验证 `generateSite()` 行为不变**

在浏览器中打开管理后台，点击「🚀 完整部署」，确认确认框中仍显示配置 diff 信息，行为与之前一致。

- [ ] **Step 4: Commit**

```bash
git add qrcode_landing/template/admin/index.html
git commit -m "refactor: extract prepareDeployConfig() from generateSite()"
```

---

### Task 2: 改造 `quickDeploy()` 为纯前端实现

**Files:**
- Modify: `qrcode_landing/template/admin/index.html` (第 1169-1204 行)

**Interfaces:**
- Consumes: `prepareDeployConfig()`, `uploadFile()`, `saveConfig()`, `clearDirty()`, `toast()`, `i18nGet()`
- Produces: 改造后的 `quickDeploy()` 无后端依赖

- [ ] **Step 1: 替换整个 `quickDeploy()` 函数**

将第 1169-1204 行的 `quickDeploy()` 函数替换为：

```javascript
async function quickDeploy(){
  const s=$('genStatus');
  if(!deployRepo||!deployToken){if(s)s.innerHTML='<span class="s-e">❌ 请先配置 GitHub 仓库和 Token</span>';toast('❌ 请先配置部署信息','error');return}
  
  const isProd=currentEnv==='production';
  
  if(s)s.innerHTML='<span style="color:#888">⏳ 正在准备配置...</span>';
  
  // 1. 拉取远程配置并合并（防多人覆盖）
  var prepResult;
  try{
    prepResult=await prepareDeployConfig();
  }catch(e){
    if(s)s.innerHTML='<span class="s-e">❌ 配置准备失败: '+e.message+'</span>';
    toast('❌ 配置准备失败','error');return;
  }
  
  // 2. PROD 确认门
  const brand=i18nGet(currentConfig?.brand?.name)||'未配置';
  const products=(currentConfig?.products||[]).length;
  const envLabel=isProd?'⚠️ 生产环境（PROD）':'灰度环境';
  const msg=`快速更新到${envLabel}\n\n目标仓库: ${deployRepo}\n分支: ${deployBranch}\n品牌: ${brand}\n产品数: ${products} 个\n配置 diff: ${prepResult.diffMsg}\n\n${isProd?'⚠️ 这是生产环境，确认快速更新配置吗？':'确认快速更新配置吗？'}`;
  if(!confirm(msg))return;
  
  if(s)s.innerHTML='<span style="color:#888">⏳ 正在生成配置文件...</span>';
  
  try{
    saveConfig();
    
    // 3. 生成 config.live.js 内容
    var now=new Date();
    var ver='v'+now.getFullYear()+(now.getMonth()+1).toString().padStart(2,'0')+now.getDate().toString().padStart(2,'0')+now.getHours().toString().padStart(2,'0')+now.getMinutes().toString().padStart(2,'0')+now.getSeconds().toString().padStart(2,'0');
    var cfgFile='config.live.js';
    const js=`window.SITE_CONFIG = ${JSON.stringify(currentConfig,null,2)};`;
    const jsWithVer=`/* ${ver} */\n`+js;
    
    // 4. 大小预检（512KB）
    if(js.length>524288){
      var sizeKB=(js.length/1024).toFixed(0);
      var b64Count=(currentConfig.products||[]).filter(function(p){return p.image&&p.image.startsWith('data:image')}).length;
      if(s)s.innerHTML='<span class="s-e">❌ 配置文件过大 ('+sizeKB+'KB > 512KB)，无法部署。<br>原因：'+b64Count+' 张图片为 base64 内联，请重新上传至 ImgBB CDN。</span>';
      toast('❌ 配置文件过大，请检查图片是否走了 CDN','error');return;
    }
    
    // 5. 直接调用 GitHub Content API 上传
    const repoMatch=deployRepo.match(/github\.com\/([^\/]+?)\/([^\/]+?)(?:\.git)?$/);
    if(!repoMatch){if(s)s.innerHTML='<span class="s-e">❌ 仓库 URL 格式错误</span>';toast('❌ 仓库URL格式错误','error');return}
    const owner=repoMatch[1],repo=repoMatch[2];
    const siteUrl='https://'+owner+'.github.io/'+repo+'/';
    var cfgSize=(js.length/1024).toFixed(0);
    
    if(s)s.innerHTML='<span style="color:#888">⏳ 正在上传配置文件 ('+cfgSize+'KB)...</span>';
    await uploadFile(owner,repo,deployBranch,cfgFile,jsWithVer,'Quick deploy: config update ['+ver+']',120);
    
    // 6. 部署后校验
    var verifyMsg='';
    try{
      await new Promise(r=>setTimeout(r,2000));
      var vr=await fetch(siteUrl+'config.live.js?t='+Date.now(),{cache:'no-store'});
      if(vr.ok){var vt=await vr.text();var vm=vt.match(/SITE_CONFIG\s*=\s*([\s\S]*?);/);if(vm){
        var vc=JSON.parse(vm[1]);
        if(JSON.stringify(vc.brand&&vc.brand.name)!==JSON.stringify(currentConfig&&currentConfig.brand&&currentConfig.brand.name)){
          verifyMsg='⚠️ 线上品牌字段暂不符（可能 CDN 缓存，几分钟后刷新）';
        }
      }}
    }catch(e){verifyMsg='⚠️ 线上校验拉取失败（可能 CDN 延迟）'}
    
    // 7. 成功
    var forceUrl=siteUrl+'?t='+Date.now();
    if(s)s.innerHTML='<span class="s-s">✅ 配置更新成功！</span><br>🌐 <a href="'+forceUrl+'" target="_blank">🔄 立即查看</a><br><span style="color:#888">⚡ 配置已秒级生效</span>'+(verifyMsg?'<br><span style="color:#E67E22">'+verifyMsg+'</span>':'');
    toast('⚡ 配置更新成功！','success');
    clearDirty();
  }catch(e){
    if(s)s.innerHTML='<span class="s-e">❌ 更新失败: '+e.message+'</span>';
    toast('❌ 更新失败: '+e.message,'error');
  }
}
```

- [ ] **Step 2: 同步到 `admin/static/index.html`**

```bash
copy "qrcode_landing\template\admin\index.html" "qrcode_landing\admin\static\index.html"
```

- [ ] **Step 3: 验证快速部署功能**

在浏览器中打开管理后台，修改一个产品名称，点击「⚡ 快速更新配置」，确认：
- 确认框显示配置 diff 信息
- 上传成功后显示访问链接
- 网站配置已更新

- [ ] **Step 4: Commit**

```bash
git add qrcode_landing/template/admin/index.html qrcode_landing/admin/static/index.html
git commit -m "feat: quickDeploy() now uses GitHub API directly, no backend needed"
```

---

### Task 3: 添加首次访问配置初始化

**Files:**
- Modify: `qrcode_landing/template/admin/index.html` (在 `initData()` 函数附近)

**Interfaces:**
- Consumes: `envConfig`, `loadLocal()`, `saveLocal()`
- Produces: `initConfigFromRemote()` 从线上拉取配置初始化 localStorage

- [ ] **Step 1: 在 `initData()` 函数之后添加 `initConfigFromRemote()` 函数**

找到 `initData()` 函数，在其后添加：

```javascript
// ===== 首次访问：从线上拉取配置初始化 =====
async function initConfigFromRemote(){
  // 如果 localStorage 已有配置，跳过
  if(loadLocal('config'))return true;
  
  const envLocked=envConfig[currentEnv]||{};
  const targetSite=envLocked.siteUrl||'';
  if(!targetSite)return false;
  
  try{
    var rr=await fetch(targetSite+'config.live.js?t='+Date.now(),{cache:'no-store'});
    if(rr.ok){
      var rt=await rr.text();
      var rm=rt.match(/SITE_CONFIG\s*=\s*([\s\S]*?);/);
      if(rm){
        var remoteConfig=JSON.parse(rm[1]);
        saveLocal('config',remoteConfig);
        currentConfig=remoteConfig;
        cachedConfig=JSON.parse(JSON.stringify(remoteConfig));
        toast('✅ 已从线上同步配置','success');
        return true;
      }
    }
  }catch(e){
    console.warn('从线上拉取配置失败:',e);
  }
  return false;
}
```

- [ ] **Step 2: 在页面初始化流程中调用 `initConfigFromRemote()`**

找到页面加载后调用 `initData()` 的地方，在其后添加 `initConfigFromRemote()` 调用。通常在登录成功后或页面初始化时：

找到 `showPage('dashboard')` 或类似的初始化调用，在其前添加：

```javascript
await initConfigFromRemote();
```

如果无法使用 await，改为：
```javascript
initConfigFromRemote().then(function(){renderPage();});
```

- [ ] **Step 3: 同步到 `admin/static/index.html`**

```bash
copy "qrcode_landing\template\admin\index.html" "qrcode_landing\admin\static\index.html"
```

- [ ] **Step 4: 验证首次访问初始化**

清除浏览器 localStorage（F12 -> Application -> Local Storage -> Clear），刷新管理后台，确认：
- 自动从线上拉取配置
- 显示「✅ 已从线上同步配置」提示
- 产品列表显示线上产品

- [ ] **Step 5: Commit**

```bash
git add qrcode_landing/template/admin/index.html qrcode_landing/admin/static/index.html
git commit -m "feat: auto-fetch config from remote on first visit"
```

---

### Task 4: 删除 Flask 后端及相关文件

**Files:**
- Delete: `qrcode_landing/admin/app.py`
- Delete: `qrcode_landing/admin/auth.py`
- Delete: `qrcode_landing/admin/__init__.py`
- Delete: `qrcode_landing/admin/__main__.py`
- Delete: `qrcode_landing/admin/requirements.txt`
- Delete: `qrcode_landing/admin/templates/` (整个目录)
- Delete: `qrcode_landing/shared/quick_deploy.py`
- Delete: `qrcode_landing/shared/deploy.py`
- Delete: `qrcode_landing/shared/config_merge.py`
- Delete: `qrcode_landing/shared/env_registry.py`
- Delete: `qrcode_landing/shared/__init__.py`
- Delete: `qrcode_landing/configurator/` (整个目录)
- Delete: `qrcode_landing/requirements.txt`
- Delete: `qrcode_landing/Dockerfile`
- Delete: `qrcode_landing/docker-compose.yml`
- Delete: `qrcode_landing/start_admin.bat`
- Delete: `qrcode_landing/push_all.bat`
- Delete: `qrcode_landing/generate_config.py`
- Delete: `qrcode_landing/cloudbaserc.json`

- [ ] **Step 1: 删除 Flask 后端文件**

```bash
del "qrcode_landing\admin\app.py"
del "qrcode_landing\admin\auth.py"
del "qrcode_landing\admin\__init__.py"
del "qrcode_landing\admin\__main__.py"
del "qrcode_landing\admin\requirements.txt"
rmdir /s /q "qrcode_landing\admin\templates"
```

- [ ] **Step 2: 删除 shared 模块**

```bash
del "qrcode_landing\shared\quick_deploy.py"
del "qrcode_landing\shared\deploy.py"
del "qrcode_landing\shared\config_merge.py"
del "qrcode_landing\shared\env_registry.py"
del "qrcode_landing\shared\__init__.py"
```

- [ ] **Step 3: 删除 configurator 目录**

```bash
rmdir /s /q "qrcode_landing\configurator"
```

- [ ] **Step 4: 删除其他后端相关文件**

```bash
del "qrcode_landing\requirements.txt"
del "qrcode_landing\Dockerfile"
del "qrcode_landing\docker-compose.yml"
del "qrcode_landing\start_admin.bat"
del "qrcode_landing\push_all.bat"
del "qrcode_landing\generate_config.py"
del "qrcode_landing\cloudbaserc.json"
```

- [ ] **Step 5: 验证网站仍正常工作**

直接在浏览器中打开 `qrcode_landing/template/admin/index.html`，确认管理后台功能正常（不依赖 Flask）。

- [ ] **Step 6: Commit**

```bash
git add -A
git commit -m "refactor: remove Flask backend and all Python dependencies"
```

---

### Task 5: 部署到 Vercel

**Files:**
- Create: Vercel 项目配置（通过 Vercel Dashboard）

- [ ] **Step 1: 将网站文件推送到 GitHub 仓库**

将 `template/` 目录下的文件推送到 PROD 仓库（`tyla-rita-brand-site`）的 `gh-pages` 分支：

```bash
cd qrcode_landing\template
git init
git remote add origin https://github.com/Test2025-start/tyla-rita-brand-site.git
git checkout -b gh-pages
git add .
git commit -m "Static site with pure-static admin panel"
git push origin gh-pages --force
```

- [ ] **Step 2: 在 Vercel 中导入项目**

1. 访问 https://vercel.com 并用 GitHub 账号登录
2. 点击 "New Project"
3. 选择 `tyla-rita-brand-site` 仓库
4. 配置：
   - Framework Preset: Other
   - Build Command: 留空
   - Output Directory: `/` (根目录)
5. 点击 "Deploy"

- [ ] **Step 3: 验证 Vercel 部署**

- 访问 Vercel 分配的 URL（如 `tyla-rita-brand-site.vercel.app`）
- 确认网站正常加载
- 访问 `/admin/` 确认管理后台可用
- 在手机上访问验证速度

- [ ] **Step 4: 对 DEV 环境重复相同步骤**

用 `dev-tyla-rita-brand-site` 仓库重复 Step 1-3。

---

### Task 6: 端到端验证

- [ ] **Step 1: 在手机浏览器中访问管理后台**

- 打开 Vercel URL + `/admin/`
- 登录管理后台
- 填入 GitHub Token 和 ImgBB Key

- [ ] **Step 2: 修改产品并快速部署**

- 修改一个产品名称
- 点击「⚡ 快速更新配置」
- 确认配置秒级生效
- 在手机上打开网站验证变更

- [ ] **Step 3: 验证 PROD 确认门**

- 确认 PROD 环境快速部署时显示警告标识
- 确认需要显式确认才能部署

- [ ] **Step 4: 验证配置大小预检**

- 上传一张大图片作为 base64（不走 CDN）
- 尝试快速部署，确认被 512KB 限制阻止

- [ ] **Step 5: 验证首次访问初始化**

- 清除浏览器 localStorage
- 刷新管理后台
- 确认自动从线上拉取配置

- [ ] **Step 6: Commit final**

```bash
git add -A
git commit -m "test: end-to-end verification complete"
```
