# 三个底栏动作：SDK 接入与业务边界

适配业务动作时读本文件；只核对尺寸／主题时读组件和验收资料即可。`data-action` 只是事件标识，不能自动保存、选材或发布。项目已有 handler 时核对它最终调用的 SDK 方法、产物与错误处理，复用该链路，不再叠加监听。

## 先核对契约和已有业务

通过当前项目的官方文档入口获取目录，再按实际目录读取 `api.call`、`api.client-version`、`api.save-image`、`api.post-note`，需要文件转换时加读 `api.temp-file`，需要浏览器选材时读 `media`。CLI 示例以项目实际环境替换 `<环境>`：

```sh
redminitool docs topics --env '<环境>' --json
# 例如核对浏览器选材时，若目录中有 media 专题
redminitool docs get media --env '<环境>' --json
```

若 `docs get` 返回 `DOCS_TOPIC_NOT_FOUND`，用同一环境的 `docs topics --json` 重读目录，选择与当前动作相符的 `data.topics` 键，再取一次正文。此步骤只读取文档，无需触发保存、选材或发笔记操作。

不要猜测未收录的专题 ID。`chooseMedia` 尚无独立专题时，核对项目实际 SDK 的公开契约或用户提供的官方资料。这里的接入摘要于 2026-12-02 对照 SDK 的 `src/sdk.ts`、`src/apis/chooseMedia.ts`、`src/apis/saveImageToPhotosAlbum.ts`、`src/apis/postNote.ts` 及对应 schema 核验；不是整个 SDK 手册或宿主支持声明。资料冲突时先核对实际 SDK／客户端契约，不凭方法名补协议。

逐级判空 `window.xhs && window.xhs.miniTool`，再检查方法是否为函数。核对已确认的最低版本：保存相册当前文档注明 `9.42+`，`chooseMedia` 按本次产品确认从客户端 `9.59` 起支持。不要为其他能力编造最低版本；SDK 有方法仍可能收到宿主“不支持”。保持项目已有登录、业务条件和授权流程，不自行加权限、清空缓存或自动重试。

三项异步 API **不传任何回调时返回 Promise**；传 `success`／`fail`／`complete` 任一回调时返回 `undefined`。二选一，不能 `await` 带回调的调用，再把 `undefined` 当成完成。以下示例统一使用 Promise。取消 `10102`、授权拒绝 `20001/20002`、不支持 `10002` 与普通失败要区分，保留原始 `errCode/errMsg`。

## 保存本地 → saveImageToPhotosAlbum

1. 用户点击「保存本地」后，按原业务允许条件导出**当前作品**的图片，排除底栏。直接在按钮的 `click` 回调里调用保存 API。可以复用导出、校验和错误处理函数，避免把相册写入放进跨文件分发、`actions[action]()` 或 `run('save', task)` 的任务回调，静态检测可能无法关联到用户点击（`JS-MEDIA-001`）。
2. 调用 `window.xhs.miniTool.saveImageToPhotosAlbum({ filePath })`。`filePath` 是有效本地图片路径或完整的 `data:image/...;base64,...`；不能直接传 `http(s)://` 网络图片或浏览器 `blob:` URL。Canvas 可用当前作品画布的 `toDataURL('image/png')`；大图可按已确认的 `writeTempFile({ data })` 契约先转临时文件。
3. 处理真实成功、取消与失败。首次可能弹相册授权；取消／拒绝／失败保留作品并反馈，能力缺失或不支持明确提示，不把下载链接、Toast 或 mock 当作保存成功。

## 上传素材／重新上传 → chooseMedia

这里“上传素材”是用户选择素材的入口文案，**`chooseMedia` 不负责服务器上传**。

- **客户端版本门槛为 `9.59.0`（`9.59+`）**，不是 SDK npm 包版本。已确认低于该版本时，即使 SDK 暴露了 `chooseMedia` 函数，也不调用它；在用户点击中直接走 `input type="file"` 选材。
- 按 `api.client-version` 在页面初始化／SDK 就绪时逐级读取 `window.xhs.launchOptions.miniToolEnv.buildVersion`；同步值缺失时，先确认 `getLaunchOptions` 是函数，再异步获取并缓存有效版本。去掉末三位编译序号后比较：例如 `9590000 → 9590` 表示 `9.59.0`，`9589999 → 9589` 仍低于门槛。不要用 `parseFloat('9.59')` 或字符串大小比较，也不能把编译序号当客户端版本。
- 无法取得有效版本时保留“版本未知”，不据此推断原生能力已支持或客户端过旧；方法存在时先反馈版本未确认，重新获取成功后再让用户点击。方法缺失本身仍是独立的降级依据。提前完成异步版本读取，不能在原点击里 `await` 后再自动打开文件选择器。
- 调用 `window.xhs.miniTool.chooseMedia({ mediaTypes, minSelectCount, maxSelectCount })`。`mediaTypes` 从实际业务支持的 `image`／`video`／`livePhoto` 中选择；整数满足 `1 ≤ minSelectCount ≤ maxSelectCount ≤ 18`。不要把单图示例提升成所有项目的数量限制。
- 成功返回 `tempFiles`，按最终选择顺序处理；主文件为当前小工具的 `tempFilePath`，还含 `assetId`、`fileType`、`size`、宽高和 `livePhotoStatus`，实况另有 `liveVideoTempFilePath`。保留真实值，不伪造素材 ID／`xhsfile://tmp/` 路径，不把本会话路径当永久地址。重选可将上次原生 `tempFiles` 作为 `defaultSelectedList`，不要混入浏览器 File。
- 先解码、检查项目原有的格式／大小约束，再原子接入作品；成功前保留旧作品。初始无素材显示“上传素材”，实际接入成功后显示“重新上传”。空结果、取消、拒绝或导入失败不改成成功状态。
- **仅已确认客户端低于 `9.59`、方法缺失或宿主明确返回 `10002` 不支持时**，允许由用户通过 `input type="file"` 选图片／视频。低版本或方法缺失可在原始点击中直接 `input.click()`；异步收到 `10002` 后显示可点击的文件选择入口，让用户再次点击，避免丢失用户手势后自动唤起失败。
- 浏览器返回 `File`／`FileList`，不是 `tempFiles`，也不保证原生实况和相册预选能力。沿原业务解码 File 后接入，不生成假的 `assetId` 或本地原生路径。`accept` 只是选择提示，仍要检查真实素材；取消不改旧作品，同一文件应能再次选择。
- 授权拒绝 `20001/20002`、调用受限、预览受限、参数错误、超时、文件读写失败和普通错误**不能触发 file input 降级**。原生选材失败不另行上传、换源或自动重试。

## 发笔记 → postNote

调用的是 `window.xhs.miniTool.postNote`，大小写不能写成 `postnote`。

- 普通发布把当前作品产物放入 `mediaInfo` 对象，至少一种实际媒体资源；图文为 `image_resources: [{ url }]`，视频为 `video_resources: { video_url, cover_url? }`，实况为 `live_photo_resources: [{ url, video_url }]`。沿用已确认的标题、正文、`pageType` 等业务参数；不要自己 JSON.stringify，SDK 负责普通媒体参数序列化。
- 示例用当前作品的 PNG data:URI，避免猜测选材临时路径、网络图片或浏览器 blob 在发布侧是否可用。其他来源先核对目标宿主支持；保存相册不支持网络 URL，不能据此推导 `postNote` 的媒体契约也相同。
- 有明确素材发布需求时才用已确认的 `material` 结构（非空 `items` 与 `snapshot_cover_image`）；SDK 此时忽略普通 `mediaInfo/pageType`。底栏不定义素材 key、上传服务或客态恢复协议，也不默认套用年度诗篇业务载荷。
- **成功只表示进入发布页路由，不代表笔记已发表、审核通过或素材导入完成**。不伪造 `noteId`，不凭成功回执推进“已发布”业务状态，不立即删除仍被原生引用的文件。取消或失败如实反馈、保留作品，不自动再次唤起发布页。

## Few-shot：单张图片创作页的动作接线

这是可改写的接线示例，不是新 SDK 或业务状态库。`app` 是项目已有业务层：`canRun(action)` 包含原允许条件，`exportCurrentImage()` 导出当前作品，`prepareSelection(selection)` 只解码／校验，`commitSelection(next)` 成功后才更新作品。项目的会话／作品版本校验和迟到结果保护放在这两个选材方法中，失败不得先清空旧作品。`setUploadLabel` 只更新选材按钮的文字 span，保留图标；`feedback` 和 file input 入口操作使用项目已有 UI。

增加业务适配函数 `app.getClientVersion()`，同步返回按上述文档校验并去掉编译序号的缓存值（如 `9590`），未就绪或读取失败返回 `null`。这不是 SDK 方法；先完成异步预取，再连接按钮，仍要保留版本未知时的处理。`feedback('upload', 'version-unknown')` 应明确提示无法确认版本，不能显示选材成功。

```js
function bindPublishActions(saveButton, getMiniTool, app) {
  var busy = false;
  var fileFallbackAllowed = false;

  if (saveButton) {
    saveButton.addEventListener('click', async function () {
      if (busy || !app.canRun('save')) return;
      busy = true;
      try {
        var api = requireMethod('saveImageToPhotosAlbum');
        var path = await imagePath();
        if (!app.canRun('save')) return;
        await api.saveImageToPhotosAlbum({ filePath: path });
        app.feedback('save', 'saved');
      } catch (error) {
        reportFailure('save', error);
      } finally {
        busy = false;
      }
    });
  }

  function syncLabel() {
    app.setUploadLabel(app.hasMedia() ? '重新上传' : '上传素材');
  }
  function requireMethod(name) {
    var api = getMiniTool();
    if (!api || typeof api[name] !== 'function') {
      throw { errCode: 10002, errMsg: name + ':fail not supported' };
    }
    return api;
  }
  function reportFailure(action, error) {
    var status = error && error.errCode === 10102 ? 'cancelled' :
      error && error.errCode === 10002 ? 'unsupported' : 'failed';
    app.feedback(action, status, error);
    return { status: status, error: error };
  }
  async function run(action, task) {
    if (busy || !app.canRun(action)) return { status: 'blocked' };
    busy = true;
    try {
      return await task();
    } catch (error) {
      return reportFailure(action, error);
    } finally {
      busy = false;
    }
  }
  async function imagePath() {
    var path = await app.exportCurrentImage();
    if (typeof path !== 'string' || !path.trim() || /^(https?:|blob:)/i.test(path)) {
      throw new Error('当前作品必须导出为有效本地图片或 image data:URI');
    }
    return path; // 完整格式与文件有效性仍由业务导出流程、SDK 和宿主核对。
  }
  async function acceptSelection(selection) {
    var next = await app.prepareSelection(selection);
    if (!app.canRun('upload')) return { status: 'blocked' };
    app.commitSelection(next);
    syncLabel();
    return { status: 'selected' };
  }
  return {
    syncLabel: syncLabel,
    select: function () {
      if (busy || !app.canRun('upload')) return Promise.resolve({ status: 'blocked' });
      var api = getMiniTool();
      var clientVersion = app.getClientVersion();
      var versionKnown = Number.isSafeInteger(clientVersion) && clientVersion > 0;
      if (fileFallbackAllowed || (versionKnown && clientVersion < 9590) ||
          !api || typeof api.chooseMedia !== 'function') {
        fileFallbackAllowed = true;
        app.openFileInput(); // 必须仍在用户点击的同步调用栈中。
        return Promise.resolve({ status: 'picking-file' });
      }
      if (!versionKnown) {
        app.feedback('upload', 'version-unknown');
        return Promise.resolve({ status: 'version-unknown' });
      }
      return run('upload', async function () {
        var result;
        try {
          result = await api.chooseMedia({ mediaTypes: ['image'], minSelectCount: 1, maxSelectCount: 1 });
        } catch (error) {
          if (!error || error.errCode !== 10002) throw error;
          fileFallbackAllowed = true;
          app.showFileFallback(); // 提示用户再次点击同一选材入口，不自动 input.click()。
          return { status: 'fallback-required' };
        }
        if (!result || !Array.isArray(result.tempFiles) || !result.tempFiles.length) {
          throw new Error('选材结果为空，保留原作品');
        }
        return acceptSelection({ kind: 'native', tempFiles: result.tempFiles });
      });
    },
    fromFile: function (file) {
      if (!fileFallbackAllowed) return Promise.resolve({ status: 'blocked' });
      if (!file) return Promise.resolve({ status: 'cancelled' });
      return run('upload', function () { return acceptSelection({ kind: 'file', file: file }); });
    },
    publish: function () {
      return run('publish', async function () {
        var api = requireMethod('postNote');
        var path = await imagePath();
        if (!app.canRun('publish')) return { status: 'blocked' };
        await api.postNote({ mediaInfo: { image_resources: [{ url: path }] } });
        app.feedback('publish', 'publish-page-opened');
        return { status: 'publish-page-opened' };
      });
    }
  };
}
```

在 SDK 准备好后，用实际命名空间绑定上述动作：保存已在上面绑定，把 `select/publish` 对接对应事件入口，每项只绑定一次。按钮禁用与 handler 内的 `canRun` 保持一致。初始调用 `syncLabel()`；作品被其他业务入口更新时也通过既有渲染流程同步文案。示例的 `busy` 只防动作并发，不能替代登录、授权或作品版本校验。

```js
var saveButton = document.querySelector('[data-action="save"]');
var actions = bindPublishActions(saveButton, function () {
  return window.xhs && window.xhs.miniTool;
}, app);
document.querySelector('[data-action="upload"]').addEventListener('click', actions.select);
document.querySelector('[data-action="publish"]').addEventListener('click', actions.publish);
// fileInput 为项目已有的 <input type="file" accept="image/*">，示例只处理单张图片。
// app.openFileInput：先清空 fileInput.value，再在原始点击中调用 fileInput.click()。
// app.showFileFallback：提示用户再次点击同一选材入口；select 会在同步点击中打开文件选择器。
fileInput.addEventListener('change', function () {
  var file = fileInput.files && fileInput.files[0];
  actions.fromFile(file);
  fileInput.value = ''; // File 对象已保留，允许下次再选同一文件。
});
actions.syncLabel();
```

视觉示例集仍只记录 UI 点击。用本文件的示例核对代码／SDK mock，并按 [验收说明](verification.md) 测失败分支；真实相册授权、File／原生临时路径解码、进入发布页与跨端素材消费需要目标宿主实测。没有回执就写“未验证”，不能写“已保存／已上传／已发表”。
