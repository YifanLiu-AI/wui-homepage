# wui.me · Yi Fan 的个人主页搬家了

**[打开现在的研究主页 ↗](https://yifanliu-ai.github.io/)**　·　[更新论文、项目和联系方式](https://github.com/YifanLiu-AI/yifanliu-ai.github.io)

如果你从旧简历或书签找到这里，请把新地址 `https://yifanliu-ai.github.io/` 加入收藏。打开旧首页 `wui.me` 时，页面会自动带你过去。浏览器拦住跳转时，点页面上的新地址即可。

**Yi Fan’s homepage has moved.** [Visit the current site](https://yifanliu-ai.github.io/) for research and contact information. This repository keeps old bookmarks working.

[![Bookmark checks](https://github.com/YifanLiu-AI/wui-homepage/actions/workflows/bookmarks.yml/badge.svg)](https://github.com/YifanLiu-AI/wui-homepage/actions/workflows/bookmarks.yml)
[![离线检查使用 Node.js 24](agent-harness/badges/node.svg)](agent-harness/check-redirect.mjs)
[![Minimal Light 主题 CC0 1.0](agent-harness/badges/theme.svg)](LICENSE)

## 试一条旧书签

在仓库根目录用 Node.js 24 运行下面的命令。无需安装依赖，也不会打开网页。

```sh
node agent-harness/check-redirect.mjs 'https://wui.me/?from=paper&tag=robotics#news'
```

```text
Bookmark   https://wui.me/?from=paper&tag=robotics#news
JavaScript https://yifanliu-ai.github.io/?from=paper&tag=robotics#news
Fallback   https://yifanliu-ai.github.io/
OK · source
```

脚本会把查询参数和页内锚点一起带过去。关闭 JavaScript 后，浏览器通过自动刷新或正文链接前往新首页。这两条静态路径都使用固定地址。

## 旧站还保留了什么

| 文件 | 用途 |
| --- | --- |
| [CNAME](CNAME) | 保留 GitHub Pages 使用的旧域名 `wui.me`。 |
| [index.md](index.md) 和 [redirect-home.html](_layouts/redirect-home.html) | 首页选择跳转布局。实际显示的链接、跳转脚本和 canonical 都写在布局里。 |
| [历史资料](_data/) 和 [旧版布局](_layouts/homepage.html) | 查阅早期主页、经历和研究动态。编辑这里不会更新新站。 |
| [检查脚本](agent-harness/check-redirect.mjs) 和 [验收说明](docs/PRD.md) | 复现读者打开旧书签的过程。 |

## 检查 Jekyll 构建结果

日常改动可以先离线运行跳转测试和旧版字母动画的重试测试。

```sh
node --test agent-harness/redirect.test.mjs agent-harness/letter-retry.test.mjs
```

如果还要核对 GitHub Pages 发布前的文件，请在完整检出目录使用 Ruby、Bundler 和 [Gemfile](Gemfile) 指定的 Jekyll 3.8 系列。首次安装 Ruby 依赖需要联网。

```sh
bundle install
bundle exec jekyll build
node agent-harness/check-redirect.mjs --built
```

最后一条命令会同时检查源码和 `_site/index.html`，并确认维护脚本与需求文档没有进入站点。域名解析和线上访问情况需在部署后单独确认。

## 主题与署名

旧站基于 Yaoyao Liu 的 [Minimal Light](https://github.com/yaoyao-liu/minimal-light)，沿用 [CC0 1.0](LICENSE)。感谢 [orderedlist/minimal](https://github.com/orderedlist/minimal)、[pages-themes/minimal](https://github.com/pages-themes/minimal)、[al-folio](https://github.com/alshedivat/al-folio) 和 [Xiao-Chenguang 的改进版](https://github.com/Xiao-Chenguang/minimal-light)。

部分布局和样式改编自 [oplisty 的主页](https://github.com/oplisty/oplisty.github.io)，版权归 Yue Su 和 Weidong Tang，详见 [MIT 声明](THIRD_PARTY_NOTICES.md)。复用素材时请查阅[字体许可](assets/fonts/Playfair-Display-OFL.txt)、[图标来源](assets/img/NEWS-LOGOS.md)、[前端库](assets/js/vendor/)和[机械臂模型许可](assets/models/so101/LICENSE)。

[旧站维护工具](agent-harness/WUI_HOMEPAGE.md)　·　原主题使用说明　[English](https://github.com/YifanLiu-AI/wui-homepage/blob/1673370cbcc5270827d168e7eee3d9dd3992bc70/README.md) / [简体中文](README_zh_Hans.md) / [繁體中文](README_zh_Hant.md) / [Deutsch](README_de.md)
