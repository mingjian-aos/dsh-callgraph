---
name: 建图可行性咨询
about: 想用同一口径给自己的 TS/JS 仓库出一张调用图；留 repo 与规模，我们回一次可行性判断（不承诺排期）
title: "[feasibility] <repo 名> · <大概规模>"
labels: feasibility
assignees: ""
---

<!-- 发之前请先看 docs/caliber.md 与 README「复现（三级）」一节。本仓不含构建引擎。 -->

## 1. 仓库

- 地址（可公开访问的 URL）：
- 规模：约 ___ 个 `.ts/.tsx/.js/.jsx` 文件 / ___ 个 `tsconfig`（或 package）
- 语言构成：TS ___% / TSX ___% / JS ___% / 其他 ___%
- 工作区形态：pnpm / npm / yarn / 单包 / 其他
- 更新频率（周更 / 月更 / 冻结）：

## 2. 构建

- TypeScript 版本（`tsc --version`）：
- 能否在本机跑 `tsc --noEmit` 或在代码里调用 compiler API（静态层需要）：
- 是否有 project references / 多 tsconfig：
- 是否存在声明式注册表、DI 容器或装饰器挂载（影响 static-reg 层能不能补边）：
- 有没有可跑的测试或能插桩的入口（影响 runtime 层能否交叉校验）：

## 3. 你想要什么

- [ ] 只想确认"能不能按同一口径出图"
- [ ] 想要粗估工期
- [ ] 想提前知道哪部分预计拿不到（例如动态 `require`、字符串拼接出的符号名）
- [ ] 其他（写清楚）

## 4. 说明

回的是**可行性判断**，不是报价，也不是排期承诺。判断不出来会直说，不画饼。
本仓当前只在**一个** TS monorepo 上实证（58,343 边 / 14,879 caller），数字只绑那一张图的 md5，不外推。
