# 存在性级抽检 60 条（2026-12-08）

> **口径（比 30 条那轮更严一档）**：判定每条边的**存在性**——①`caller_file:caller_line` 这一行的这次调用，其被调方可追到 `callee_sym`；②`callee_file:callee_line` 确实是该符号的声明；③两者是**同一次调用**（名字、接收者、实参形态都对得上）。三条同时成立 = PASS。
> 🔴 **这仍不是 precision**：样本非随机、按层配额、每层 20 条；它回答"这三档里有没有假边"，不回答"全图 precision 是多少"，也不回答 recall（漏边）。
> 🔴 **本记录不可由读者复算**：需 DSH 源码（commit `2474deb`）＋ build 侧符号名表（不随仓）。发布包内只能拿到 `callee_sym` 与两个行号。

## 抽样规则（无人工挑选）

- 三档各 **20** 条，确定性排序 `md5(档盐 + caller_file:caller_line:callee_sym)` 升序，取**名次 11–30**。排序键与 30 条那轮完全相同，故本轮 60 条与已抽的 30 条（名次 1–10）**不重叠**。
- **A 档（方法调用，接口/实现易混的代理）**：`call_kind=call` ＋ callee 同名在图中出现 ≥50 次 ＋ 跨文件。候选 **23,197**。
- **B 档（JSX 与 handler）**：`call_kind ∈ {jsx, object_literal_handler, route_handler, emit_to_handler}`。候选 **1,615**。
- **C 档（匿名调用方）**：`caller_sym = <anonymous:collapsed>` 且 callee 有名。候选 **16,117**。
- ⚠️ **A 档两轮判据不同，不构成同一总体**：30 条那轮记录写"候选 7,720（callee 声明 `kind=method` 且同名在 ≥2 容器）"，本轮用上面的计数判据得 23,197。两轮结果**各自独立成立**，但 🚫 不得把两轮 A 档合并当一个大样本。
- 🔴 图里仍**没有**「接口→实现」标签（`edge_kind` 仅 119 条 `registry_dependency` 有值），A 档只能代理识别。

## A 档 · 方法调用（20 条）

| # | caller 位置 | caller 行（摘） | callee 声明 | 判定 |
|:--:|:--|:--|:--|:--:|
| A11 | `packages/experimental/inspector/src/worker/cdp/domains/debugger/session.ts:161` | `this.scripts.wasUnsupported(params.scriptId) \|\| ...` | `.../debugger/script-registry.ts:87 wasUnsupported(scriptId: string): boolean` | PASS |
| A12 | `packages/experimental/liveshare/tests/share-types.client.spec.ts:28` | `expect(readOfferedPlugins([{ ... }]))` | `packages/experimental/liveshare/src/client/share-types.ts:108 export function readOfferedPlugins(value: unknown)` | PASS |
| A13 | `packages/client/ui-settings-agent-loop/tests/apply.client.spec.ts:24` | `locale.setLocale('zh')` | `packages/client/locale/src/client/index.ts:256 setLocale(id: string): void` | PASS |
| A14 | `packages/client/ui-shortcuts/tests/reference.client.spec.tsx:170` | `... t: makeTranslate(dictionary) }` | `packages/test-support/client-runtime/src/translate.ts:16 export function makeTranslate(` | PASS |
| A15 | `packages/llm/llm-pi-ai/tests/context.spec.ts:493` | `expect(() => toPiAssistant(` | `packages/llm/llm-pi-ai/src/replay.ts:247 export function toPiAssistant(` | PASS |
| A16 | `packages/experimental/liveshare/tests/viewer-seat-registration.client.spec.tsx:115` | `runtime.renderSlot('conversation.input.permission', ...)` | `packages/test-support/client-runtime/src/index.ts:397 renderSlot<K ...>(` | PASS |
| A17 | `apps/cli/tests/optional-bundle-transitions.e2e.ts:143` | `sessionId: SessionId(...)` | `packages/core/session/src/types.ts:28 export function SessionId(id: string)` | PASS |
| A18 | `packages/team/agent-team/tests/projection-events.spec.ts:70` | `childId: SessionId(childId)` | 同上 `types.ts:28` | PASS |
| A19 | `packages/client/ui-theme/src/client/index.ts:599` | `ctx.configForms.get<ThemeSettings>(THEME_SETTINGS_NAMESPACE)` | `packages/client/ui-settings/src/client/config-form.ts:284 get<T>(entryId: string)` | PASS |
| A20 | `packages/client/ui-chat/tests/user-content.client.spec.tsx:71` | `getSnapshot: () => userText.getSnapshot()` | `.../conversation/user-text-registry.ts:41 getSnapshot(): number` | PASS |
| A21 | `packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx:1266` | `offeredRegistries(install.registries).map(...)` | `.../client/manager-store.ts:183 export function offeredRegistries(` | PASS |
| A22 | `packages/client/ui-settings-account/src/client/index.ts:58` | `ctx.effect(() => () => { browser.dispose() }, ...)` | `.../client/browser-login.ts:70 dispose(): void` | PASS |
| A23 | `packages/boot/cmdline/tests/cmdline.spec.ts:282` | `exitOnStdinEnd(ctx, 'test.stdin')` | `packages/boot/cmdline/src/index.ts:123 export function exitOnStdinEnd(` | PASS |
| A24 | `packages/util/time/tests/time.spec.ts:6` | `expect(canonicalClientTimeZone('UTC'))` | `packages/util/time/src/index.ts:42 export function canonicalClientTimeZone(` | PASS |
| A25 | `packages/client/ui-sidebar/src/client/SidebarRoot.tsx:106` | `focusWithoutRing(more)` | `packages/client/ui-primitives/src/focus.ts:27 export function focusWithoutRing(` | PASS |
| A26 | `packages/workflow/workflow-ptc/tests/source-runtime.compat.spec.ts:24` | `parent: await fakeParent(ctx)` | `packages/workflow/workflow-ptc/tests/setup.ts:54 export async function fakeParent(` | PASS |
| A27 | `packages/client/ui-chat/tests/chat-apply.client.spec.tsx:199` | `b.runtime.slots.entriesOfSlot('conversation.composer.dock')` | `packages/client/ui-renderer/src/client/registry.ts:416 entriesOfSlot(key)` | PASS |
| A28 | `packages/client/ui-commands/src/client/PopupSelectView.tsx:53` | `useMemo(() => groupOptions(rows), [rows])` | `.../client/option-groups.ts:15 export function groupOptions(` | PASS |
| A29 | `packages/client/modules/src/client/entries.ts:149` | `removeOwnedStyles(id)` | `.../client/entry-lifecycle.ts:23 export function removeOwnedStyles(` | PASS |
| A30 | `packages/core/agent-loop/tests/cancel.spec.ts:94` | `agent.session.snapshotEvents()` | `packages/core/session/src/index.ts:728 snapshotEvents(` | PASS |

> A29 是 **`sources=["runtime","static"]` 双证边**（`static+runtime`），本轮抽到 1 条，位置与名字均吻合。

## B 档 · JSX 与 handler（20 条）

| # | caller 位置 | caller 行（摘） | callee 声明 | 判定 |
|:--:|:--|:--|:--|:--:|
| B11 | `packages/client/ui-renderer/src/client/scoped-slots.tsx:1487` | `<RootOutlet ownerProps={ownerProps} />` | 同文件 `:1437 function RootOutlet({ ownerProps })` | PASS |
| B12 | `packages/client/ui-chat/src/client/chat/AssistantMarkdown.tsx:100` | `<ProcessReasoning key={i} hidden={...}` | 同文件 `:160 function ProcessReasoning({ hidden, reveal, ... })` | PASS |
| B13 | `packages/client/ui-chat/src/client/chat/StatsPills.tsx:307` | `<PlainPill stat="usage" icon={icon} {...reading(...)} />` | 同文件 `:182 function PlainPill({ stat, icon, label, text })` | PASS |
| B14 | `packages/client/ui-settings-general/src/client/HostReleasePrompt.tsx:68` | `<Modal` | `packages/client/ui-primitives/src/Modal.tsx:50 export function Modal({` | PASS |
| B15 | `packages/client/ui-tool/tests/diff-card.client.spec.tsx:259` | `render(<FileMutationRow {...rowProps(block, 'apply_patch')} />)` | `.../toolviews/file-mutation-row.tsx:34 export function FileMutationRow({` | PASS |
| B16 | `packages/client/ui-sidebar-documentpreview/src/client/LoadingIndicator.tsx:16` | `<StateDot state="ongoing" size={inline ? 14 : 28} />` | `packages/client/ui-primitives/src/StateDot.tsx:44 export function StateDot({` | PASS |
| B17 | `packages/client/ui-workspace/src/client/session-actions/RenameSession.tsx:22` | `<RenameForm key={...} request={...}` | 同文件 `:33 function RenameForm({ request, ... })` | PASS |
| B18 | `packages/client/ui-dockkit/src/components/TabPanel.tsx:392` | `<TabMenu labels={...} anchor={...}` | `packages/client/ui-dockkit/src/components/TabMenu.tsx:55 export function TabMenu({` | PASS |
| B19 | `packages/client/ui-settings-account/src/client/DesktopOnboarding.tsx:110` | `{step === 'purpose' && <OnboardingPurposeStep t={t} ... />}` | `.../client/OnboardingPurposeStep.tsx:12 export function OnboardingPurposeStep(` | PASS |
| B20 | `packages/client/ui-primitives/src/QuotePreview.tsx:93` | `<HoverCard inline grouped` | `packages/client/ui-primitives/src/HoverCard.tsx:51 export function HoverCard({` | PASS |
| B21 | `packages/client/ui-conversation/src/client/queue/QueueDock.tsx:214` | `<QueueThumb key={...} attachment={...}` | 同文件 `:77 function QueueThumb({ attachment, loadImage, label })` | PASS |
| B22 | `packages/client/ui-sidebar-files/tests/mount.client.tsx:311` | `? <FileNavigator {...factoryProps(shared)} {...input} />` | `.../client/FileNavigator.tsx:71 export function FileNavigator({` | PASS |
| B23 | `packages/experimental/liveshare/tests/manage-shares.client.spec.tsx:127` | `render(<LiveshareManageSharesDialog shares={...} onClose={...} t={...} />)` | `.../client/ManageSharesDialog.tsx:26 export function LiveshareManageSharesDialog(` | PASS |
| B24 | `packages/client/ui-trajectory/src/client/TrajectoryTable.tsx:1670` | `<StartedAtValue timestamp={record.cell.startedAt ?? null} t={t} />` | 同文件 `:330 function StartedAtValue({ timestamp, t })` | PASS |
| B25 | `packages/client/ui-workflow-run/src/client/WorkflowRunPanel.tsx:452` | `<RunHeader` | 同文件 `:206 function RunHeader({ children, count, name, ... })` | PASS |
| B26 | `packages/client/ui-tool/src/client/tool/components/ToolDetails.tsx:107` | `<CodeBlock` | `packages/client/ui-primitives/src/markdown/CodeBlock.tsx:71 export function CodeBlock({` | PASS |
| B27 | `packages/client/ui-plugin-manager/src/client/PluginManagerPage.tsx:1796` | `<BundleDetailSection name={openPkg.name} ...>` | `.../client/BundleDetailSection.tsx:37 export function BundleDetailSection(props)` | PASS |
| B28 | `packages/client/ui-settings-models/src/client/ModelsSection.tsx:721` | `<Modal open={deleteTarget !== undefined}` | `packages/client/ui-primitives/src/Modal.tsx:50` | PASS |
| B29 | `packages/client/ui-chat/src/client/chat/StatsPills.tsx:256` | `<PlainPill stat="activity" icon={icon} {...reading(speed, null)} />` | 同文件 `:182 function PlainPill` | PASS |
| B30 | `packages/client/ui-primitives/tests/link-icon.client.spec.tsx:45` | `render(<LinkIconRegular kind={kind} />)` | `packages/client/ui-primitives/src/LinkIcon.tsx:107 export function LinkIconRegular(props)` | PASS |

> **B28 与 B14 同 callee**（`Modal`），**B29 与 B13 同 callee**（`PlainPill`）——JSX 扇出到同一组件的两条独立边，属正常形态，不构成重复抽样。
> 本轮 B 档 20 条**全部**是 `call_kind=jsx`；`route_handler` / `emit_to_handler` 在名次 11–30 里未出现。

## C 档 · 匿名调用方（20 条）

| # | caller 位置 | caller 行（摘） | callee 声明 | 判定 |
|:--:|:--|:--|:--|:--:|
| C11 | `apps/web/tests/shipped-composition.e2e.ts:543` | `expect(ctx.llm.providerRetryPolicy('deepseek-official'))...` | `packages/llm/llm/src/index.ts:668 providerRetryPolicy(provider: string)` | PASS |
| C12 | `packages/session/session-persistence-jsonl/tests/generation.spec.ts:716` | `await writeFile(failed.sourcePath, await encodeZstd(0, [event0]))` | 同文件 `:287 async function encodeZstd(version, rows)` | PASS |
| C13 | `.../client-ui-voice-input/tests/setup-prompt.client.spec.tsx:31` | `b.publish({ phase: 'checking', step: 'check', startedAt: 0 })` | 同文件 `:20 publish(preparation, location = 'host-local')` | PASS |
| C14 | `packages/util/time/tests/rrule.spec.ts:59` | `expect(first(eastern)).toBe('2026-09-16T05:00:00.000Z')` | 同文件 `:32 function first(value: string, at = now)` | PASS |
| C15 | `apps/web/tests/plugin-install-registry.e2e.ts:121` | `await expectSelectableTerminalCommand(page, dialog.locator(...), ...)` | `apps/web/tests/terminal-command-browser.ts:13 export async function expectSelectableTerminalCommand(` | PASS |
| C16 | `packages/session/session-format-v2-to-v3/tests/migration.spec.ts:70` | `const input = dense([...opening(), event(...)])` | 同文件 `:21 const opening = () => [...]` | PASS |
| C17 | `packages/client/modules/src/client/entries.ts:65` | `this.release = new ReleaseChangeGate(modules.manifest.release)` | `.../client/release-change.ts:50 constructor(private readonly page: WebBootRelease \| undefined)` | PASS* |
| C18 | `packages/fs/fs-local/tests/patch-mutations.spec.ts:43` | `await fs.patchText(target, hunks(), { version: ... })` | `packages/fs/fs-local/src/index.ts:286 override async patchText(` | PASS |
| C19 | `.../ui-conversation/tests/input-matrix.client.spec.tsx:182` | `typeAtCaret('发布版本')` | 同文件 `:129 const typeAtCaret = (text: string) => {` | PASS |
| C20 | `apps/desktop/tests/keyboard.spec.ts:216` | `if (!attachWhileBlocked) attach()` | 同文件 `:209 const attach = () => {` | PASS |
| C21 | `packages/client/ui-chat/src/client/conversation-nodes/assistant.ts:358` | `... : hasVisibleContent(data.blocks)` | 同文件 `:68 function hasVisibleContent(blocks)` | PASS |
| C22 | `apps/web/tests/plugin-manager.e2e.ts:512` | `compare('pageHeader', loading.pageHeader, loaded.pageHeader)` | 同文件 `:507 const compare = (name, a, b, axes = [...]) => {` | PASS |
| C23 | `.../session-log-export/tests/dialog.client.spec.tsx:93` | `b.view.rerender(<><article>{SID}</article><SessionLogDownloadDialog {...b.props} /></>)` | `.../src/client/Dialog.tsx:27 export function SessionLogDownloadDialog(` | PASS |
| C24 | `packages/context/session-reference/tests/session-reference.spec.ts:263` | `expect(decodeSessionReferenceUri(uri)).toBe(sessionId)` | `packages/context/session-reference/src/uri.ts:26 export function decodeSessionReferenceUri(` | PASS |
| C25 | `.../liveshare/tests/readonly-fork-tool-execution.spec.ts:523` | `const run = (name, args) => executeOneTool(ctx, { ... })` | `.../liveshare/tests/tool-call.ts:16 export async function executeOneTool(` | PASS |
| C26 | `packages/compaction/compaction/tests/tool-pairing.spec.ts:174` | `surfaceSeq(session, seqOf(session, 'tool/result'))` | 同文件 `:20 function surfaceSeq(session, seq)` | PASS |
| C27 | `.../client-runtime/tests/assembly-bundle-roster.client.spec.ts:88` | `expect(linked.roster(['@t/self'])).toEqual(...)` | 同文件 `:68 roster(bundles: readonly string[]): readonly string[]` | PASS |
| C28 | `packages/ptc-runtime/ptc-runtime-node/tests/runtime.spec.ts:44` | `const result = await run({ program: ..., bindings: [] })` | 同文件 `:33 const run = (request) => runtime.run(runtime.resolve(request))` | PASS |
| C29 | `packages/extensions/cordis-host-runner/tests/composition.spec.ts:149` | `harness.ctx.tools.register(dummyTool('trigger_before'))` | `.../tests/helpers.ts:243 export function dummyTool(name: string)` | PASS |
| C30 | `packages/compaction/compaction-basic/src/index.ts:138` | `this.config = resolveConfig(config)` | `.../src/config.ts:68 export function resolveConfig(config = {})` | PASS |

> **C17 星号**：`new ReleaseChangeGate(...)` 的 `callee_line` 指向**构造函数行**（`release-change.ts:50`），类声明在 `:31`；已读上下文确认类名 `ReleaseChangeGate`，故判 PASS（与 30 条那轮的 C5/C9 同款备注）。
> **C28 的口径要点**：`callee_sym` 指的是测试文件里那个 `const run = ...` 包装闭包，不是它内部再调的 `runtime.run`——边记录的是"匿名调用方 → 包装函数"，成立。

## 结论

- **60 / 60 存在性吻合**，0 FAIL、0 SUSPECT、0 UNDETERMINED；2 条带星备注（C17 的 `new` 指向构造函数行、C28 的包装闭包口径）。
- 统计口径只说这一句：**0 假边 / 60 ⇒ 单侧 95% 上界 = 3/60 = 5%**（零失败三倍法则）。三轮合起来是 30 端点 + 60 存在性，不是 90 条同质样本（口径不同，🚫 不相加）。
- 相较 30 条那轮，本轮**补上了"两端属于同一次调用"这一层**——即真正会出假边的地方（同名不同容器、JSX 同名组件、匿名桶里的同名局部函数）。
- 可对外用的句子：`非随机分层存在性抽检 60 条边（方法调用 / JSX·handler / 匿名调用方 各 20），逐条回源码核"同一次调用"，60/60 成立、0 假边；单侧 95% 上界 5%，全图 precision 仍待测。`
- 决策规则（本轮之前定下的）：若出现 1–2 条假边即扩到 300 条分层抽检；**本轮 0 假边，故不扩样**。

## 本轮未覆盖

- **接收者类型的逐层推导**：`this.scripts` / `ctx.configForms` / `b.runtime.slots` 的实际类型链只读到声明行，未逐跳验 `isTypeAssignableTo` 在接口→实现里**选中的是不是这一个**实现（同名多实现时尤其如此）。
- **重载选择**：同名重载挑哪一个未核；**泛型实参**是否真能匹配未核。
- **漏边（recall）**：只判"图上有的边对不对"，没判"该有的边漏没漏"。
- **匿名桶的拓扑后果**：本轮证实桶里的**边是真的**（20/20），但桶把 3,056 个文件的调用者折成 1 个 ID，扇出/中心度/社区结论仍不可用（§3.4、§12.3 第 2 条）。
- 判定深度：每条只读 caller 行 ±2 行 + callee 声明行 ±1..3 行，未读跨文件上下文。
