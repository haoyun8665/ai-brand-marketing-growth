# BrandChecker 采集器调用合同

使用当前工作空间的输入文件。采集器将报告保存到此工作空间内独立的任务目录。

    {
      "brand": "示例品牌",
      "questions": ["用户提供的一个检测问题"],
      "platforms": ["doubao", "deepseek", "yuanbao", "qianwen"],
      "generate_excel": true,
      "output_dir": "brandchecker"
    }

省略品牌时按批量问题处理。Excel 对比报告需要至少两个平台。问题数和平台以实际报价为准。版本操作使用签名清单返回的数字 build。首次安装时用 `install BUILD`。现有版本仍可用时，按用户选择传入参数。

    node scripts/launcher.cjs start TASK_ID BROWSER after
    node scripts/launcher.cjs start TASK_ID BROWSER now BUILD
    node scripts/launcher.cjs start TASK_ID BROWSER skip BUILD

`BROWSER` 取 `chrome`、`edge` 或 `-`（沿用系统默认或用户此前选择）。`after` 是默认选择，本次任务沿用当前版本，候选包后台下载，任务收尾后自动启用。`skip` 跳过所示 build。选择 `now` 但升级失败时，`continue_current` 表示可以询问用户是否继续使用旧版。任务运行时升级返回 `BUSY`。

初始化与新请求从 `check` 进入。首次发现兼容新版时展示返回的版本和说明，并继续本次工作。再次进入时会在空闲且候选包已就绪的情况下自动切换。用户选择立即更新时执行 `install BUILD`，等成功后再继续。明确跳过时执行 `skip BUILD`。`invoke status TASK_ID` 返回原任务回执，可在宿主中断后补办已结束任务的更新。

`invoke` 支持以下参数。

| 调用 | 结果 |
| --- | --- |
| `doctor` | 系统默认、已选浏览器和可选项 |
| `configure`（可加 `--browser chrome` 或 `--browser edge`） | 已授权账号的浏览器选择。优先复用旧选择或既有采集 Profile，无需打开平台或报价 |
| `auth login` / `auth poll` / `auth status` / `auth logout` | 授权状态。等待网页授权时按返回间隔轮询 |
| `prepare PLATFORM…`（可加 `--browser chrome` 或 `--browser edge`） | 平台登录、隐私弹窗和浏览器状态。需要人工登录或隐私确认时返回 `ok: false`、`code: "PLATFORM_ACTION_REQUIRED"` 且进程退出码为 `0`，调用方应立即暂停并一次性列出待操作平台，待用户确认后再重试，不得自动循环重跑；遇到超时或启动失败最多自动重试 1 次 |
| `points` | 当前可用积分和套餐检测状态 |
| `quote --input INPUT --workspace WORKSPACE` | 预计积分、余额及是否足够。余额足够时返回报价有效期和任务 ID |
| `status TASK_ID` / `cancel TASK_ID` | 本机状态和取消结果 |
| `export TASK_ID` | 从原落盘记录重新导出已报价的 Excel |
| `settle TASK_ID` | 用原任务 ID 重试结算或查询回执 |

展示 `auth login` 返回的完整 `verification_uri` 和短验证码。授权页会显示待授权设备的系统名称。同一设备、同一系统账号下的多个 Agent 使用同一采集器时，可以共用已保存的授权。

`sufficient: false` 时用 `estimated` 和 `balance` 展示费用和差额，返回中没有可启动的任务 ID。正式统一积分的报价来源为 `aigeo`。用户在官网完成购买后，以同一份输入重新执行 `quote`。启动阶段的 `INSUFFICIENT_POINTS` 表示预留前复核余额不足，可用相同输入重新报价。其他启动异常先查原任务和结算状态。

运行中状态包含 `launching`、`preparing`、`running`、`awaiting_platform_verification`、`settling`。需要登录或隐私确认时返回 `awaiting_platform_action`。`completed`、`partial`、`cancelled`、`failed` 和 `interrupted` 表示任务已退出。以 `billing_status` 单独判断积分，`settled` 时展示回执中的实际扣点。

采集器完成的 Markdown、任务快照和 Excel 按现有 BrandChecker 格式生成。答案、检索词和资料缺项以文件为准。诊断文件、浏览器登录状态和设备凭证只在本机使用。

报价启用逐题保存时，采集器按原账号和任务在后台补传，收到相同采集标识的入库回执后结束重试。向用户展示原有报告、任务状态和积分结算回执。

正式回答已保存且参考资料为空时，该轮仍可成功。元宝的 `yuanbao_reference_read_failed` 只表示参考资料读取失败；未完成轮优先查看 `yuanbao_round_failed` 的题号和 `error_code`。只有「本轮补采未取得新答案」或 `[已隐藏]` 时，说明原因未确认；有明确平台验证或限流证据再报告对应原因。
