# 底栏接入

## 只取组件需要的文件

按原工程接入 `assets/publish-bar/` 中必要的 HTML 片段、局部 CSS 和实际主题用到的 SVG。已有 React/Vue 组件时将片段融入现有模板，不向多入口工程额外复制一个可被构建器发现的 HTML 页面；只支持一种主题时无需复制另一组图标。按最终页面／打包器位置调整 `icons/` 路径，并确认原构建会收集这些资源。

```html
<link rel="stylesheet" href="./publish-bar/publish-bar.css">
<!-- 在此插入 publish-bar.html，img src 对应 ./publish-bar/icons/。 -->
```

组件的类名与 CSS 变量限定在 `minitool-*` 命名空间，默认浅色；视觉片段无外部字体、图标、框架或业务 API 依赖；业务接线按下文单独完成。改成 JSX／Vue 模板时保留分组、按钮、尺寸和图标。已有相同底栏时只修正差异。下方静态引用仅为示意，不替换项目已有入口或构建方式；规范 JSON、完整设计包和示例不是运行时依赖。

## 主题：一个值，同时切图文

| 方案 | `data-publish-theme` | 保存／重传图标 | 辅助前景 | 发布前景 |
| --- | --- | --- | --- | --- |
| 浅色 | `light` | `save-light.svg` / `upload-light.svg` | 黑 80% | 品牌红 |
| 深色 | `dark` | `save-dark.svg` / `upload-dark.svg` | 白 84% | 白色 |

React／Vue 用同一个主题状态决定属性与图标路径；静态 H5 可在项目已有主题入口中使用：

```js
// bar 为本次底栏元素；theme 取项目已确认的 light 或 dark。
bar.setAttribute('data-publish-theme', theme);
bar.querySelector('[data-action="save"] img').src = iconBase + '/save-' + theme + '.svg';
bar.querySelector('[data-action="upload"] img').src = iconBase + '/upload-' + theme + '.svg';
```

`data-publish-theme` 只影响 CSS，不会自动修改图片。自定义纯色时只在该底栏覆盖 `--minitool-bar-surface`；发布文字与描边共用 `--minitool-bar-publish-foreground`。更换底色不代表现有方案对比度仍合格，按 [配色验证](verification.md) 检查。不要自行添加深色阈值、深红 Token 或强制的自动配色算法。

## 动作：接 SDK，复用已有业务流程

`data-action="save"` → `saveImageToPhotosAlbum`，`upload` → `chooseMedia`（客户端 `9.59+`；已确认低版本或选材能力不支持时使用 file input），`publish` → `postNote`。完整参数、版本确认、降级和示例在 [动作与 API 接入](actions.md)。属性本身没有业务实现，不能以“绑定已有回调”代替核对回调最终调用的 API。

使用项目现有事件系统连接，图标和文字属于同一个按钮；已接好的事件不重复绑定。原始设计片段按已有素材状态写“重新上传”，新建空作品应先显示“上传素材”，在选材成功并接入作品后更新文案，取消或失败不改状态。纯视觉示例仍只记录点击，不能直接当作正式业务实现。

## 定位与安全区

| 项目已有模式 | 处理方式 |
| --- | --- |
| 宿主提供，视口已扣除 Bar | 不绘制、不追加同一段留白 |
| 宿主提供，覆盖 H5 | 仅按宿主契约的遮挡范围避让 |
| H5 自绘，正常文档流 | 保持文档流，不加固定层占位 |
| H5 自绘，固定覆盖正文 | 实测整个覆盖层高度，用于正文避让 |

固定模式只有在宿主未消费安全区时才给外层添加 `env(safe-area-inset-bottom, 0px)`。完整覆盖高度包括已经消费的 inset，正文只使用该高度一次，并保留原内边距。示意：

```css
.publish-dock {
  position: fixed;
  left: 0; right: 0; bottom: 0;
  padding-bottom: env(safe-area-inset-bottom, 0px);
}
.editor-content {
  padding-bottom: calc(var(--editor-original-bottom) + var(--publish-covered-height));
}
```

沿用项目布局同步机制，将整个 `.publish-dock` 的实际高度写入 `--publish-covered-height`；尺寸变化后同步。可参考 [fixed.html](../assets/examples/fixed.html) 的测量与 resize 回退，示例中的 34px 仅是模拟 inset。祖先有 transform 或独立滚动容器时先确认真实覆盖范围；键盘、弹层与层级沿用项目策略。

## 示例与维护

按需取一个：[浅色](../assets/examples/light.html)、[深色](../assets/examples/dark.html)、[自定义深红](../assets/examples/custom-red.html)、[固定底栏](../assets/examples/fixed.html)。示例的作品内容、卡片和模拟开关都不是官方组件。

`assets/publish-bar/` 从原始设计资产确定性抽取，保留原尺寸、颜色及 SVG，仅合并 CSS 并限定作用域。维护设计资产后运行 `python3 scripts/extract-component.py`，用 `--check` 检查抽取结果；不要分别手改两套数值。消费此 Skill 时直接使用已抽取组件，无需运行抽取脚本。
