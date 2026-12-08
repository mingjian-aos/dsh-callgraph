# 端点级抽检 30 条（2026-12-08）

> **口径**：只核每条边的**两个端点**——①caller 行确实引用这个名字；②`callee_file:callee_line` 确实是该符号的声明行。两条同时成立 = PASS。
> 🔴 **这不是 precision**：它不回答"这条边该不该存在"，也不回答"漏了哪些边"，更不外推全体。
> 🔴 **本记录不可由读者复算**：需要 DSH 源码（commit `2474deb`）与 build 侧符号表（不随仓）。发布包内只能定位到 `callee_sym` 与两个行号，不能判真伪。
> ⏭ **后续升级**：本轮只核两个端点。同日另做了**存在性级 60 条**（排序键相同、取名次 11–30，与上表零重叠；逐条核「两端属于同一次调用」，60/60 成立、0 假边），见 [`oracle-sample-60-existence.md`](./oracle-sample-60-existence.md)。两轮口径不同，🚫 不相加。

## 抽样规则（无人工挑选）

- 三档各 10 条，确定性排序：`md5(caller_file:caller_line:callee_sym)` 升序取前 10。
- **A 档（接口/实现易混的代理）**：callee 的声明是 `method`，同名方法在 ≥2 个容器（class / interface）里出现，且跨文件。候选 **7,720**。
- **B 档**：`call_kind ∈ {jsx, object_literal_handler, route_handler, emit_to_handler}`。候选 **1,615**。
- **C 档**：`caller_sym = <anonymous:collapsed>` 且 callee 有名。候选 **16,117**。
- 🔴 图里**没有**「接口→实现」标签：`edge_kind` 只在 119 条 `registry_dependency` 上有值，其余为 null；`resolve_method` 只有 `tsc_checker / runtime_instrument / s4_rule_match` 三档。故 A 档只能**代理识别**，不得据此声称「接口→实现共 N 条」。

## A 档 · 方法调用（接口/实现易混）

| # | caller 位置 | caller 行 | callee 位置 | 判定 | 备注 |
|:--:|:--|:--|:--|:--:|:--|
| A1 | `packages/client/ui-subagent/src/client/index.ts:70` | `ctx.slots.entries('conversation.session.header.actions.subagent.footer').length > 0` | `packages/client/ui-renderer/src/client/registry.ts:403 entries(key: keyof SlotMap & string)` | PASS | 同名方法在多个容器里出现，绑到了 renderer 的注册表 |
| A2 | `apps/desktop/tests/update-schedule.spec.ts:39` | `await f.schedule.check()` | `apps/desktop/src/update-schedule.ts:59 async check(manual = false)` | PASS | |
| A3 | `packages/experimental/liveshare/tests/viewer-seat-registration.client.spec.tsx:115` | `runtime.renderSlot('conversation.input.permission', { locked: false }, { session })` | `packages/test-support/client-runtime/src/index.ts:397 renderSlot<K>(...)` | PASS | 测试宿主实现，属同进程替换 |
| A4 | `packages/client/ui-theme/src/client/index.ts:599` | `ctx.configForms.get<ThemeSettings>(THEME_SETTINGS_NAMESPACE)` | `packages/client/ui-settings/src/client/config-form.ts:284 get<T>(entryId: string)` | PASS | |
| A5 | `packages/client/ui-chat/tests/user-content.client.spec.tsx:71` | `getSnapshot: () => userText.getSnapshot()` | `packages/client/ui-conversation/src/client/conversation/user-text-registry.ts:41 getSnapshot(): number` | PASS | |
| A6 | `packages/client/ui-settings-account/src/client/index.ts:58` | `ctx.effect(() => () => { browser.dispose() }, ...)` | `packages/client/ui-settings-account/src/client/browser-login.ts:70 dispose(): void` | PASS | |
| A7 | `packages/client/ui-chat/tests/chat-apply.client.spec.tsx:199` | `b.runtime.slots.entriesOfSlot('conversation.composer.dock')` | `packages/client/ui-renderer/src/client/registry.ts:416 entriesOfSlot(key)` | PASS | |
| A8 | `packages/client/ui-agent-preset/src/client/section-store.ts:95` | `this.ctx.locale.bind('settings.agentPreset')('standardUnavailable')` | `packages/client/locale/src/client/index.ts:460 bind(ns: string): Translate` | PASS | |
| A9 | `packages/api/session-controller/tests/manager.client.spec.ts:82` | `await session.prompt([{ type: 'text', text: 'first' }], 'queue')` | `packages/api/session-controller/src/client/sessions/session.ts:257 async prompt(` | PASS | |
| A10 | `packages/client/web/src/mount.ts:21` | `scope.effect(() => scope.uiRenderer.mount(container), 'web boot: application mount')` | `vendor/cordis/src/fiber.ts:424 effect(execute: () => Effect, label)` | PASS | |

## B 档 · JSX 与 handler

| # | caller 位置 | caller 行 | callee 位置 | 判定 | 备注 |
|:--:|:--|:--|:--|:--:|:--|
| B1 | `packages/client/ui-settings-account/src/client/AccountMenu.tsx:58` | `<Toast key={signInNotice} text={t('modelSignInRequired')} ... />` | `packages/client/ui-primitives/src/Toast.tsx:46 export function Toast(...)` | PASS | |
| B2 | `packages/client/ui-chat/tests/chat-stats.client.spec.tsx:546` | `return <StatsPills {...p} />` | 同文件 `:21 function StatsPills(props: StatPillProps)` | PASS | 同文件内组件 |
| B3 | `packages/client/ui-schedule/src/client/DeliveryHistory.tsx:136` | `<StateDot state="ongoing" />` | `packages/client/ui-primitives/src/StateDot.tsx:44 export function StateDot(...)` | PASS | |
| B4 | `packages/client/ui-workspace/src/client/rows/WorkspaceBrowser.tsx:153` | `<Menu` | `packages/client/ui-primitives/src/Menu.tsx:156 export function Menu(...)` | PASS | 多行 JSX，起始行 |
| B5 | `packages/client/ui-plugin-market/src/client/DiscoverSection.tsx:214` | `<MarketIcon src={entry.icon} size={ICON} />` | 同文件 `:44 function MarketIcon({ src, size })` | PASS | |
| B6 | `packages/client/ui-plan/tests/plan-preview.client.spec.tsx:241` | `const first = render(<PlanReviewOpen {...props} />)` | `packages/client/ui-plan/src/client/PlanCard.tsx:72 export function PlanReviewOpen(...)` | PASS | |
| B7 | `packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx:1113` | `<StateDot state="ongoing" />` | `packages/client/ui-primitives/src/StateDot.tsx:44 export function StateDot(...)` | PASS | |
| B8 | `packages/client/ui-tool/src/client/tool/components/ToolRow.tsx:360` | `<ReadBlock {...readBody} labels={readLabels} ... />` | `packages/client/ui-primitives/src/ReadBlock.tsx:69 export function ReadBlock(` | PASS | |
| B9 | `packages/experimental/inspector/src/host/plugin.ts:94` | `disposers.push(ctx.webServer.register({` | 同文件 `:96 handler: (req, res) => {` | PASS* | **注册关系不是调用**：端点吻合，`call_kind=route_handler` 记录的是"注册到 handler" |
| B10 | `packages/experimental/client-ui-stats/src/client/StatsTable.tsx:1317` | `<MixBar tools={turn.tools} />` | 同文件 `:685 function MixBar({ tools })` | PASS | |

## C 档 · 匿名调用方（caller 被折叠）

| # | caller 位置 | caller 行 | callee 位置 | 判定 | 备注 |
|:--:|:--|:--|:--|:--:|:--|
| C1 | `packages/llm/plugin-package-inventory-deepseek/tests/inventory.spec.ts:312` | `ctx.agentPresets.inspectCompositions(agentScope.ctx)` | `packages/preset/agent-preset-registry/src/index.ts:180 inspectCompositions(ctx?)` | PASS | caller 是测试里的匿名闭包，位置真 |
| C2 | `packages/client/ui-dockkit/tests/components.client.spec.tsx:189` | `controller.floatTab(getPane(...).tabs[0]!)` | `packages/client/ui-dockkit/src/engine/controller.ts:245 floatTab(tabId, rect?)` | PASS | |
| C3 | `packages/web/tool-web/tests/tool-web.spec.ts:195` | `expect(presentSearchResult({ queries: ['q'] }, toolResult(...)))` | `packages/web/tool-web/src/search.ts:237 export function presentSearchResult(...)` | PASS | |
| C4 | `apps/desktop/tests/update-window.spec.ts:19` | `const f = setup(platform, false)` | 同文件 `:8 function setup(platform = 'darwin', ...)` | PASS | |
| C5 | `packages/client/ui-primitives/src/markdown/MarkdownText.tsx:70` | `private readonly parser = new IncrementalMarkdownParser(parseGfm)` | `packages/client/ui-primitives/src/markdown/incremental.ts:185 constructor(...)` | PASS* | `new` 指向**构造函数行**（类声明体内），非类首行 |
| C6 | `packages/experimental/client-ui-voice-input/tests/mount.client.spec.ts:70` | `await b.ctx.plugin({ inject: [...inject], apply: ctx => mountVoiceInput(ctx, REMOTE) })` | `.../src/client/mount.ts:72 export async function mountVoiceInput(...)` | PASS | |
| C7 | `packages/client/connection/tests/client-apply.client.spec.ts:294` | `browser.setOnline(false)` | 同文件 `:32 setOnline(online: boolean): void` | PASS | |
| C8 | `packages/experimental/cua/tests/api.spec.ts:259` | `f.dispatch.mockResolvedValueOnce(state({ windowId: 23, ... }))` | 同文件 `:46 function state(overrides: Record<string, JsonValue> = {})` | PASS | 调用嵌在 `mockResolvedValueOnce` 实参里 |
| C9 | `packages/session/session-persistence/tests/storage-contract.spec.ts:303` | `const lost = new SessionOwnershipLostError(id)` | `packages/session/session-persistence/src/errors.ts:61 constructor(readonly sessionId: SessionId)` | PASS* | 同 C5：`new` → 构造函数行 |
| C10 | `packages/client/ui-theme/tests/corner-shape-styles.client.spec.ts:53` | `const rules = parseRules(withoutComments.slice(guard!.start + 1, ...))` | `packages/client/ui-theme/tests/stylesheet-scan.ts:25 export function parseRules(css: string)` | PASS | |

## 结论

- **30 / 30 端点吻合**，0 SUSPECT、0 FAIL；3 条带星备注（B9 是注册关系、C5/C9 的 `new` 指向构造函数行）。
- 能说的只有一句：**这三档里没有看到端点错位**。**不能**说 precision 是多少，也不能写命中率——抽样非随机、样本 30、只核两端点。
- 如果要对外写，建议原句（**已被 60 条那轮取代，对外优先用后者**）：`非随机分层抽查 30 条边（接口/实现代理 / JSX·handler / 匿名调用方 各 10），端点全部吻合；全套 precision 仍待测。`

## 本轮未覆盖

- **重载选择**：同名重载挑的是哪一个；`isTypeAssignableTo` 判定的接口→实现**选对了没有**。
- **泛型实参**：调用处实参与 callee 声明是否真能匹配。
- **漏边**：本轮只看"图上有的边对不对"，没看"图上没有的边漏没漏"——后者才是 recall，需模块级穷尽标注。
- 判定只读了两行源码（caller 行 + callee 声明行），未读上下文语义。
