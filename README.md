<h1 align="center"><img src="packages/chatgpt/assets/icon.png" width="76" height="76" alt=""><br>Goodwen</h1>
<p align="center"><strong>简体中文</strong> · <a href="README.en.md" lang="en">English</a></p>

在智能体对话里，把你选定的材料做成问卷。用 Goodwen 发布填写链接，收到答卷后，回到对话里问「大家最想改什么？哪些回答支持这个结论？」

[在线收卷](#在线收卷) · [本地 Codex](#本地-codex) · [豆包插件提交包](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-doubao.zip) · [全部下载](https://github.com/goodwen-cloud/goodwen/releases/latest)

<picture>
  <source media="(max-width: 600px)" srcset="docs/media/survey-flow-mobile.svg">
  <img src="docs/media/survey-flow.svg" alt="在 ChatGPT 或 WorkBuddy 起草问卷，负责人在 Goodwen 网页审核发布后分享填写链接，再回到对话分析答卷。豆包提供开发者提交包。本地 Codex 另支持试填和局域网收卷。">
</picture>

## 在线收卷

适合发给外地客户，或需要持续几天收集反馈的问卷。发布后，电脑关机也能收卷。

### 连接 Goodwen

- **ChatGPT**　进入 Plugins，选择「添加自定义 MCP 服务器」，地址填 `https://goodwen.cc/mcp`，身份验证选 OAuth。[连接教程](https://goodwen.cc/agents/chatgpt)
- **WorkBuddy**　在连接器目录搜索并添加 Goodwen。[连接教程](https://goodwen.cc/agents/workbuddy)

按提示在 [Goodwen](https://goodwen.cc/login) 登录并授权，回到对话中选择 Goodwen。

**豆包**　[插件提交包](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-doubao.zip)已随开源版本发布，供开发者上传草稿和联调。豆包商店上架另行办理。[构建和提审说明](docs/build-plan.md#豆包提交包)

### 用两道题做一次服务回访

> 列出我可用的 Goodwen 工作区。等我选好后，创建一份不计分的服务回访。第一题问整体体验，选项是「满意」「还可以改进」。第二题问「你希望我们保留或改进什么？」请给我草稿审核链接。

1. **审核问卷**　工作区所有者或管理员打开审核链接，在 Goodwen 网页核对题目、选项和计分设置，点「确认发布」。
2. **发给客户**　回到对话里说「为刚批准的版本创建公开填写链接」。把返回的**填写链接**发给客户，审核链接留给负责人。[审核与发放教程](https://goodwen.cc/help/review-and-distribute)
3. **分析答卷**　有人提交后，继续在同一段对话里问下面的问题。[答卷分析教程](https://goodwen.cc/help/read-and-analyze)

> 查看刚发布的服务回访，统计每个选项的人数。按提及人数排列改进建议，每条附上对应的题目和填写者原话。

## 本地 Codex

想先在自己电脑上试填，或让现场同事连同一 Wi-Fi 作答，可以使用本地技能。试填和局域网收卷无需 Goodwen 账号。准备好运行环境后，这两步可以离线完成。对话拟题仍使用智能体的模型。

打开 [Goodwen 的 Codex 安装说明](https://goodwen.cc/agents/codex?lang=zh-CN#install)，复制当前正式版的安装提示词，粘贴到本机 Codex。首次校验需要联网，结果应为《服务体验回访》、共 2 道题。

安装后，新开一个 Codex 会话，试试这句话。也可以附上自己的材料，说明想问谁、想弄清什么。

> 用 $goodwen 把自带的《服务体验回访》示例复制到当前工作目录。校验并保存问卷，给我作者试填链接。

打开链接，点「开始作答」，逐题保存，在「核对并提交」页检查选项和简答。作者试填单独记录。想改题时，在对话里说明要改哪里，再试填新版本。

<details>
<summary>离线安装（Windows、macOS、Linux）</summary>

在能联网的设备上下载目标电脑对应的 ZIP。三个离线包都内置了运行环境。[Windows x64](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-windows-x64.zip) · [macOS Apple Silicon](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-macos-arm64.zip) · [Linux x64（glibc）](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-linux-x64.zip)

解压并把整个 `goodwen` 文件夹复制到 Codex 技能目录。Windows 默认为 `%USERPROFILE%\.codex\skills\`，macOS 和 Linux 默认为 `~/.codex/skills/`。新开会话，使用上面的试填提示词。

</details>

### 现场收卷和导出

在作者试填页点「在局域网发放」，把生成的地址发给同一网络下的同事。包含 `127.0.0.1` 的预览地址仅供自己试填。收卷期间保持电脑和本地服务运行。结束后可以让 Codex 停止服务，已提交的答卷仍保存在本机。

> 统计这版服务回访每个选项的人数，把简答原文一起导出到当前目录的 `feedback.csv`。

<details>
<summary>查看填写者在手机上核对答卷的示例</summary>

<img src="docs/media/answer-review.png" width="300" alt="手机核对页显示所选的「还可以改进」和一条具体建议，填写者可以逐题修改再提交。">

</details>

### 把本地问卷发给外地客户

在作者试填页点「发布到 Goodwen，获取公网链接」。首次连接时，核对要保存到个人工作区的问卷范围，按提示登录并授权。负责人在网页确认发布后，回到试填页点「我已审核，获取链接」。[本地发布操作图](docs/media/publish-guide.svg)

已有的本地答卷留在原设备。需要导入历史答卷时，先核对目标工作区、已发布的版本和答卷数量，再单独确认。

## 教程与源码

- 从作者试填到手机作答的完整示例、终端命令及旧版升级步骤，见[图文教程](docs/guide.md)。在线答卷的筛选和分析见[官网教程](https://goodwen.cc/help/read-and-analyze)。
- 本机运行器和示例位于 [skills/goodwen](skills/goodwen/)。[ChatGPT](packages/chatgpt/)、[WorkBuddy](packages/workbuddy/) 和[豆包](packages/doubao/) 提交包复用在线技能，各自提供客户端配置。
- 每次正式发行，GitHub Actions 从同一提交构建、校验并发布三个本地安装包，以及 [ChatGPT 插件](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-chatgpt.zip)、[WorkBuddy 连接器](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-workbuddy.zip)和[豆包插件](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-doubao.zip)提交包。平台提审由发布人另行办理。
- 开发使用 Python 3.12。[构建说明](docs/build-plan.md) · [最新发布](https://github.com/goodwen-cloud/goodwen/releases/latest) · [SHA-256 校验清单](https://github.com/goodwen-cloud/goodwen/releases/latest/download/SHA256SUMS)

[Apache-2.0 许可证](LICENSE) · [第三方声明](NOTICE)
