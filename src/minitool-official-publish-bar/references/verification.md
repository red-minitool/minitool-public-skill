# 底栏验收

## 配色检查

在 Skill 目录运行，无第三方依赖：

```sh
python3 scripts/check-contrast.py --surface color.surface-light --auxiliary light --publish color.brand-red
python3 scripts/check-contrast.py --surface color.surface-dark --auxiliary dark --publish color.white
# 自定义底色示例；不是新增的官方深红 Token。
python3 scripts/check-contrast.py --surface '#BE3636' --auxiliary dark --publish color.white
```

颜色支持原包的解析 Token 或 `#RRGGBB`／`#RRGGBBAA`，底色必须为实际不透明纯色。脚本读取抽取组件的 SVG，合成 alpha 后用未舍入结果判断严格 `> 3.4`；退出 0 表示所选配色通过，1 表示未达标，2 表示输入无效。它不选择主题、不覆写文件，也不检查 DOM 是否应用了这些颜色。

**已知冲突**：规范图中 `#FF2442` 底配白 84% 辅助图文，合成后仅约 **2.9679:1**；同一底色上的纯白发布前景约 **3.7614:1**。保留原图和 alpha，报告辅助操作未通过，不因截图有对勾就放行；调整背景或确认整组前景方案后复测。可用 [反例](../assets/examples/contrast-conflict.html) 复现：

```sh
python3 scripts/check-contrast.py --surface '#FF2442' --auxiliary dark --publish color.white
```

浅色标准红与底色比值约 3.4199，不能先舍入到 3.4 再判断。3.4 是设计自定义阈值，不等于 WCAG AA 声明；近红 HSV 范围只是尝试白色方案的建议，不代替最终计算。

## 先核对动作指引与接线

按 [动作与 API 接入](actions.md) 记录三个按钮到 SDK API 的映射、当前契约来源及项目业务入口。给出实际代码位置和 mock 调用回执；只写 `onSave/onUpload/onPublish` 或显示成功 Toast 不能证明接入完成。

| 场景 | 本地 SDK mock 必须核对 |
| --- | --- |
| 三个动作正常执行 | 保存调用 `saveImageToPhotosAlbum({filePath})`；选材调用 `chooseMedia` 并接收 `tempFiles`；发布调用 `postNote({mediaInfo})`，入参均来自当前作品／实际选择结果，每次操作只调用对应方法一次 |
| 未选素材与重新选择 | 初始“上传素材”；解码并接入作品后变为“重新上传”；取消、读取失败、空结果不丢弃旧作品，不伪造 `assetId` 或本地路径 |
| 选材能力缺失 | 用户点击时打开 file input；读取所选 File，沿项目既有解码流程成功接入后更新作品，不能只触发选择器或改文案 |
| 客户端低于 9.59 | 用 `9.58.x` 等有效版本且 SDK 仍有 `chooseMedia` 的 mock；用户点击时同步打开 file input，原生方法零调用；File 解码成功后才更新作品和文案，取消／失败保留旧作品 |
| 客户端达到 9.59 | `9.59.0`、更高版本且方法存在时走原生选材；按去掉编译序号的值判断，不因 `9.58.x` 的编译序号较大而放行 |
| 客户端版本未知 | 同步版本缺失时先尝试已存在的 `getLaunchOptions`；仍未知且方法存在时不调用原生选材、不误走低版本降级，反馈版本未确认；读取恢复后再次点击可正常选材。方法缺失时仍可独立走 file input |
| 选材返回 10002 | 展示由用户再次点击的 file input 入口，不依赖异步 catch 中自动唤起；再次选择后验证实际 File 的接入 |
| 取消、授权拒绝和普通失败 | 分别模拟 10102、20001/20002 和普通错误；原作品不变，不自动降级，不显示业务成功；保存／发布失败同样保留作品并反馈 |
| 原业务条件禁止、操作进行中 | 按钮与直接 handler 都拒绝调用 API；恢复条件后正常；迟到的选材结果按项目会话／作品版本策略处理 |
| 发布回执 | 只提示“已打开发布页”等准确语义，不宣称已发表或已审核，不立即清理仍被原生引用的素材 |

mock 只替换 `window.xhs.miniTool` 的公开方法，不调用私有 bridge。Promise 测试不传回调；使用回调形态时真实触发 `success/fail/complete`，不把返回 `undefined` 当作调用完成。输入 File 的解码、原生路径消费和真实授权还须在目标宿主验证。

## 浏览器样式核对

| 检查 | 通过依据 |
| --- | --- |
| 结构与尺寸 | 三按钮完整且独立，无重叠／裁字；业务区 56px，图标 24×24，辅助项 48×43，发布 116×40；辅助排版 12/14px、400，发布 16/24px、500 |
| 实际配色 | 背景无渐变或图案；发布透明底、文字与 0.5px 描边同色；SVG 加载正确，无额外 opacity；按计算样式验证对比度 |
| 窄屏 | 375px、项目最小支持宽度及较宽视口下文案可见、无横向溢出；320px 可作压力样本，不是新增断点 |
| 正文避让 | 滚到底后末项完整位于固定 Bar 上方；改变窗口／inset 后占位同步，安全区仅消费一次。示例 0／34px inset 对应整体 56／90px |
| 改动范围 | 原页面、其他按钮样式与作品导出区域保持原有行为；只连接已确认的 SDK／业务动作，不重复绑定 |

使用项目已有浏览器工具读取 rect、`getComputedStyle()`、图标实际文件和截图。可参考 [示例集](../assets/examples/index.html)，不用为了验收强制安装另一套框架。

按实际结果标记通过／不通过／未验证。真实设备安全区、键盘与弹层、宿主遮挡协议和三个 API 的真实结果必须另行联调；现有视觉示例按钮只记录 UI 事件。设计包没有定义的热区、最窄宽度、深色阈值及按下／禁用／加载态不补造成官方规范。
