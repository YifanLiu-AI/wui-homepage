---
published: false
---

# 让多年以前的书签还能找到作者

一位同行从旧简历里打开 `wui.me`，想找 Yi Fan 最新的研究和联系方式。即使浏览器关掉了 JavaScript，读者也应该能从这张页面抵达[现在的主页](https://yifanliu-ai.github.io/)。

## 读者会遇到什么

| 访问方式 | 期望结果 |
| --- | --- |
| 直接打开旧首页 | 自动前往新首页。脚本使用 `location.replace`，避免按“返回”时再次经过跳转页。 |
| 从带参数的旧链接进入 | 脚本原样拼接浏览器提供的 `search` 和 `hash`。重复参数、空值和已经编码的字符都保留。 |
| 关闭 JavaScript | 页面用 `meta refresh` 立即前往新首页。 |
| 同时关闭自动刷新 | 页面正文中有明确可点的新地址。 |

最后两种情况使用固定首页地址。页内锚点能否定位到具体小节，取决于新站有没有保留对应的标题或元素。

## 维护范围

[旧域名](../CNAME) 仍是 `wui.me`。[首页](../index.md) 使用 [redirect-home 布局](../_layouts/redirect-home.html)，布局直接给出新站的 canonical 地址、脚本目标、刷新目标与正文链接。四处都应指向同一个 HTTPS 首页。查询参数只能作为数据传递，不能决定目标域名。

旧站的履历和站点工具保留用于查阅。要发新论文、补充项目或修改联系方式，请去[当前主页仓库](https://github.com/YifanLiu-AI/yifanliu-ai.github.io)。本仓库只维护根路径 `/` 的入口，其他文章路径需要单独规划。

## 改动后怎样检查

在仓库根目录使用 Node.js 24 运行以下命令。

```sh
node agent-harness/check-redirect.mjs 'https://wui.me/?tag=A&tag=B#news'
node --test agent-harness/redirect.test.mjs
```

预览的脚本结果应为 `https://yifanliu-ai.github.io/?tag=A&tag=B#news`，静态链接应为 `https://yifanliu-ai.github.io/`。测试读取真实模板，用模拟的浏览器地址执行其中的跳转表达式。测试还会在内存里改错链接、去掉查询参数或调换顺序，确认检查器能发现这些问题。

用 [README 的构建步骤](../README.md#检查-jekyll-构建结果) 检查生成的 HTML。发布后另行核实旧域名解析、HTTPS、浏览器最终落点和返回键行为。离线检查只验证本站文件，不探测线上服务。
