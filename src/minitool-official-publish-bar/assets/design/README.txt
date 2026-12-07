小工具官方底部组件 · 研发精简包

范围：保存本地、重新上传、发笔记三个业务按钮及56px操作区。
数据来自Figma section 5240:18463中的组件5252:7547。

接入
1. 引入tokens.css与component.css，将component.html片段放入宿主底部容器。
2. 片段默认使用light主题。切到dark时，同时将两个图标文件名的-light.svg改为-dark.svg。
3. 容器宽度随宿主变化，左右两组采用space-between。固定到底部的定位和页面内容避让由宿主处理。
4. 系统底部安全区由宿主统一处理；尚未处理时，Web接入层可使用padding-bottom: env(safe-area-inset-bottom, 0px)。宿主已处理时不要重复添加。
5. 图标保留原始24×24尺寸与自身alpha，不再叠加整个图标的透明度。
6. data-action只表示接入事件的标识；保存、上传和发布功能由研发绑定相应接口。
7. 只记录PingFang SC字体名，字体由运行环境或项目提供。

Token
33个业务token，包含颜色、排版、尺寸、间距与浅深主题语义别名。
每个token的扩展字段记录来源；整理后的名字不等于原Figma变量名称。
Labels/Title是真实Figma变量，Light/Dark的原值保留在sources.json中。
color.black为从辅助操作黑色前景提取的纯黑基色，已改用业务节点作来源。
tokens.json采用DTCG2025.10的值类型和别名结构；tokens.resolved.json提供扁平解析结果。

规则
忠实保留当前设计的严格>3.4:1阈值，透明前景先与实际底色合成再计算。
近红HSV范围是建议。未定义的交互状态、深色判定、深红值和完整配色候选顺序见rules.json。
本包提供浅深两个已存在方案，没有补造完整自定义背景配色算法。

边界
完整规范截图、照片和字符面板示例、文档预览页面和主题切换脚本不进入本包。
系统手势条的几何token与绘制代码不进入本包。
业务操作区为56px；不附带固定的设备参考宽度、系统参考高度或组间剩余空白值。

来源：https://www.figma.com/design/owRG7yuFyf5HcMQF4mMIZW?node-id=5240-18463
