# Rule / Skill 模板目录

这个目录用于存放可复用模板，避免每次从零创建。

## 目录结构

- `rule-template.mdc`：Rule 模板（放到 `.cursor/rules/` 后生效）
- `skill-template/SKILL.md`：Skill 模板（放到 `.cursor/skills/<skill-name>/SKILL.md` 后生效）

## 使用方式

### 1) 创建新的 Rule

1. 复制 `rule-template.mdc` 到 `.cursor/rules/`。
2. 重命名为业务相关名称，例如：
   - `sql-lineage-standard.mdc`
3. 修改 frontmatter：
   - `description`
   - `globs` 或 `alwaysApply`
4. 填写规则正文。

### 2) 创建新的 Skill

1. 复制 `skill-template` 目录到 `.cursor/skills/<你的skill名>/`。
2. 将 `SKILL.md` 中的：
   - `name`
   - `description`
   - 步骤与示例
   替换为你的实际内容。

## 快速自检

- Rule：
  - 文件后缀必须是 `.mdc`
  - 位于 `.cursor/rules/`
  - frontmatter 有效
- Skill：
  - 路径必须是 `.cursor/skills/<name>/SKILL.md`
  - frontmatter 包含 `name` 与 `description`
  - `description` 需写清“做什么 + 何时触发”
