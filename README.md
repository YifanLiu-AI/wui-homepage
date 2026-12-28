# WUI · 学术主页与命令行编辑器

[![CLI 与主页构建](https://github.com/YifanLiu-AI/wui-homepage/actions/workflows/bookmarks.yml/badge.svg)](https://github.com/YifanLiu-AI/wui-homepage/actions/workflows/bookmarks.yml)
[![Minimal Light 主题 CC0 1.0](agent-harness/badges/theme.svg)](LICENSE)

用一个命令加入近况、更新实验室经历，或者修改个人介绍，再用 Jekyll 看整页效果。编辑器把内容写回原有 YAML 文件，每次修改都能查看历史、撤销和重做。

**[访问 Yi Fan 现在的研究主页 ↗](https://yifanliu-ai.github.io/)** · [English CLI guide](agent-harness/cli_anything/wui_homepage/README.md) · [助手技能](skills/cli-anything-wui-homepage/SKILL.md) · [复现测试](agent-harness/cli_anything/wui_homepage/tests/TEST.md)

这里保留了 `wui.me` 的学术主页源码和编辑工具。公开首页继续将旧书签带到[新站](https://github.com/YifanLiu-AI/yifanliu-ai.github.io)。在这个仓库编辑内容和预览都不会更新新站。

## 先看看现有内容

在 macOS 或 Linux 上准备 Python 3.10+。下面的命令用 Python 3.11 创建独立环境。仅编辑和查看 YAML 时，可以先跳过 Ruby。

```bash
git clone https://github.com/YifanLiu-AI/wui-homepage.git
cd wui-homepage
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install ./agent-harness
cli-anything-wui-homepage project info
cli-anything-wui-homepage profile show
cli-anything-wui-homepage news list
```

| 想改什么 | 命令 | 对应文件 |
| --- | --- | --- |
| 姓名、个人介绍、学校和链接 | `profile show`、`profile set` | [_config.yml](_config.yml) |
| 实验室、导师、角色、起止时间 | `experience list/add/update/remove` | [experience.yml](_data/experience.yml) |
| 有日期的近况 | `news list/add/update/remove` | [news.yml](_data/news.yml) |
| 研究方向和简介 | `interest list/add/update/remove` | [interests.yml](_data/interests.yml) |

## 加一条近况，再撤销

先在自己的工作副本中试一遍。第一条只预演，第二条实际写入，新的近况会排在最前面。

```bash
cli-anything-wui-homepage --dry-run news add --date "2026.08" --text "Demo update."
cli-anything-wui-homepage news add --date "2026.08" --text "Demo update."
cli-anything-wui-homepage history list
cli-anything-wui-homepage news list
cli-anything-wui-homepage history undo
```

需要恢复时运行 `cli-anything-wui-homepage history redo`。编辑器在 `.wui-cli/session.json` 记录文件快照。列表编号从 1 开始，移除条目需要 `--yes`。连续编辑可以运行 `cli-anything-wui-homepage repl`。

从别的目录调用时，用 `--project` 指定仓库的绝对路径。下面的例子从仓库根目录开始，先记下路径，再到上一级目录查看经历、预演一次简介修改。括号里的命令结束后，终端仍在仓库根目录。

```bash
homepage="$PWD"
(
  cd .. || exit 1
  cli-anything-wui-homepage --project "$homepage" --json experience list
  cli-anything-wui-homepage --project "$homepage" --json --dry-run profile set --bio "Research in robotics."
)
```

## 在本地看完整学术主页

构建使用 [Gemfile](Gemfile) 指定的 Jekyll。CI 使用 Ruby 3.1 和 Bundler 2.5.23。准备好这两个工具后，在仓库根目录运行以下命令，打开 [本地预览](http://127.0.0.1:4000/) 查看介绍、近况、经历和研究方向。

```bash
bundle config set --local path vendor/bundle
bundle install
cli-anything-wui-homepage site status
cli-anything-wui-homepage site build
python -m http.server 4000 --bind 127.0.0.1 --directory _site
```

修改内容后重新构建，再刷新页面。新增经历时，省略 `--logo` 会显示机构和实验室名称，省略 `--advisor-url` 会直接显示导师姓名。

只想查看生成文件，可以直接检查 `_site/index.html`。默认构建通过[本地预览插件](agent-harness/cli_anything/wui_homepage/utils/preview/homepage.rb)在 Jekyll 读取页面后切换到[学术布局](_layouts/homepage.html)，保留 [index.md](index.md) 原文。

## 检查公开入口

按 `Ctrl+C` 停止预览服务后，可用下列命令在同一个 `_site/` 下重新生成[公开跳转页](_layouts/redirect-home.html)。要同时保留两份输出，请在构建学术主页时用 `--destination` 指定另一个独立目录。

```bash
cli-anything-wui-homepage site build --published
node agent-harness/check-redirect.mjs --built
```

检查脚本使用 Node.js 24。跳转脚本会保留查询参数和页内锚点，脚本不可用时仍有自动刷新和可点击的新站地址。两种构建都只生成本地文件。

[编辑器结构](agent-harness/WUI_HOMEPAGE.md) · [使用场景与验收](docs/PRD.md) · [更多命令](agent-harness/cli_anything/wui_homepage/README.md)

## 主题与署名

旧站基于 Yaoyao Liu 的 [Minimal Light](https://github.com/yaoyao-liu/minimal-light)，沿用 [CC0 1.0](LICENSE)。感谢 [orderedlist/minimal](https://github.com/orderedlist/minimal)、[pages-themes/minimal](https://github.com/pages-themes/minimal)、[al-folio](https://github.com/alshedivat/al-folio) 和 [Xiao-Chenguang 的改进版](https://github.com/Xiao-Chenguang/minimal-light)。

部分布局和样式改编自 [oplisty 的主页](https://github.com/oplisty/oplisty.github.io)，版权归 Yue Su 和 Weidong Tang，详见 [MIT 声明](THIRD_PARTY_NOTICES.md)。复用素材时请查阅[字体许可](assets/fonts/Playfair-Display-OFL.txt)、[图标来源](assets/img/NEWS-LOGOS.md)、[前端库](assets/js/vendor/)和[机械臂模型许可](assets/models/so101/LICENSE)。

原主题使用说明　[English](https://github.com/YifanLiu-AI/wui-homepage/blob/1673370cbcc5270827d168e7eee3d9dd3992bc70/README.md) / [简体中文](README_zh_Hans.md) / [繁體中文](README_zh_Hant.md) / [Deutsch](README_de.md)
