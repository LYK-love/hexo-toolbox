# hexo-toolbox

[中文](README.md) | [English](README_EN.md)

一个面向 Hexo 文档处理的交互式 CLI。目前支持批量编辑 front-matter 的 `categories` 与 `tags`，未来可扩展更多处理能力。它会在输出目录生成修改后的副本，不会改动原文件。

## 安装

```bash
pip install -e .
```

## 使用

```bash
hexo-toolbox --root /path/to/hexo/source
```

它能做什么：
- 递归扫描目录中的 Hexo Markdown 文件
- 全文搜索（包含 front-matter 与正文）
- 交互式编辑 `categories` 与 `tags`
- 将修改后的文件写到输出目录，保留相对路径结构

工作原理：
1. 扫描 root 下的 `.md` 文件
2. 用搜索词筛选命中文件
3. 解析 front-matter 与正文
4. 交互式修改 tags/categories
5. 将修改后的文件输出到 `--out-dir`（不会覆盖原文件）

流程：
1. 全文搜索（包含 front-matter 与正文）
2. 选择要编辑的文件（支持 1,3,5-8 / all）
3. 逐篇编辑并保存到输出目录

参数：
- `--root <dir>`：文章根目录（可省略，交互输入）
- `--out-dir <dir>`：输出目录，默认 `./outputs`
- `--regex`：正则搜索
- `--case-sensitive`：大小写敏感

编辑命令：
- 进入编辑界面后输入 `?` 查看完整语法与示例

工作方式：
- 只读取原文件，从不覆盖
- 写回时 `tags`/`categories` 强制为 YAML 行列表
- 输出目录保留相对路径结构：`<root>/a/b.md -> <out_dir>/a/b.md`

声明：
本项目由 AI（Codex）生成。

许可证：
MIT License，详见 [LICENSE](LICENSE)。

测试：
```bash
pytest
```
