<h1 align="center"><img src="packages/chatgpt/assets/icon.png" width="76" height="76" alt=""><br>Goodwen</h1>
<p align="center"><a href="README.md" lang="zh-CN">简体中文</a> · <strong>English</strong></p>

Turn the material you choose into a survey in a conversation with your AI agent. Share a Goodwen response link, then return to the conversation and ask “What do people most want us to change? Which answers support that?”

[Collect online](#collect-online) · [Local Codex](#local-codex) · [Doubao submission ZIP](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-doubao.zip) · [All downloads](https://github.com/goodwen-cloud/goodwen/releases/latest)

<picture>
  <source media="(max-width: 600px)" srcset="docs/media/survey-flow-mobile.en.svg">
  <img src="docs/media/survey-flow.en.svg" alt="Draft in ChatGPT or WorkBuddy, approve on Goodwen, share the response link and analyze responses in chat. A Doubao submission ZIP is available for developers. Local Codex also supports previews and collection over Wi-Fi.">
</picture>

## Collect online

Share a survey with customers anywhere and keep collecting responses even when your computer is off.

### Connect Goodwen

- **ChatGPT** — Open Plugins, choose **Add custom MCP server**, enter `https://goodwen.cc/mcp` and select OAuth. [Connection guide](https://goodwen.cc/agents/chatgpt?lang=en)
- **WorkBuddy** — Find and add Goodwen in the connector directory. [Connection guide](https://goodwen.cc/agents/workbuddy?lang=en)

Follow the prompts to [sign in to Goodwen](https://goodwen.cc/login?lang=en) and authorize the connection. Return to the chat and select Goodwen.

**Doubao** — The [plugin submission ZIP](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-doubao.zip) is available for developers to upload and test a draft. The Doubao store listing is pending. [Build and submission guide (Chinese)](docs/build-plan.md#豆包提交包)

### Try a two-question feedback survey

> List my Goodwen workspaces. After I choose one, create an unscored survey in English about a service visit. Ask “How was your visit?” with the choices “Good” and “Could be better”. Then ask “What would you like us to keep or improve?” Give me the draft review link.

1. **Review the survey.** The workspace owner or an admin opens the review link on Goodwen, checks the questions, choices and scoring, then selects **Publish**.
2. **Share it.** Back in chat, ask “Create a public response link for the version I just approved.” Send customers the **response link**. Keep the review link for the approver. [Publishing guide](https://goodwen.cc/help/review-and-distribute?lang=en)
3. **Read the results.** Once responses arrive, try the prompt below in the same conversation. [Response analysis guide](https://goodwen.cc/help/read-and-analyze?lang=en)

> Count how many people chose each option in the survey we just published. Rank suggested improvements by how many people mentioned them. Include the question and a respondent quote for each.

## Local Codex

Use the local skill to try the survey on your computer or collect responses from people on the same Wi-Fi. Once the runtime is installed, both work offline without a Goodwen account. Drafting in chat still uses your agent’s model.

Open the [Goodwen installation guide for Codex](https://goodwen.cc/agents/codex?lang=en#install), copy the installation prompt for the current release and paste it into local Codex. The first validation requires internet access and reports the sample survey title and two questions.

Start a new Codex session and try this prompt. To work with your own material, attach it and tell the agent who will answer and what you want to learn.

> Use $goodwen to copy the bundled service visit feedback example into my working directory. Validate and save it, then give me the author preview link.

Open the link and select **English** to try the example as a respondent. Answer both questions and review your answers before submitting. Goodwen records previews separately from responses collected through a shared link. To revise a question, describe the change in chat and open the new preview.

<details>
<summary>Offline installation for Windows, macOS or Linux</summary>

On a computer with internet access, download the ZIP for the computer that will run Goodwen. Each offline package includes its runtime. [Windows x64](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-windows-x64.zip) · [macOS on Apple Silicon](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-macos-arm64.zip) · [Linux x64 with glibc](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-linux-x64.zip)

Extract the ZIP and copy the entire `goodwen` folder into your Codex skills directory. The default is `%USERPROFILE%\.codex\skills\` on Windows and `~/.codex/skills/` on macOS and Linux. Start a new session and use the preview prompt above.

</details>

### Collect and export responses on site

In the author preview, choose **在局域网发放** (share on the local network). Send the generated address to people on the same network. The `127.0.0.1` address only works on your computer. Keep the computer and local service running until everyone submits. You can then ask Codex to stop the service. Saved responses stay on your computer.

> Count how many people chose each option in this version. Include their written comments and export the responses to `feedback.csv` in my working directory.

<details>
<summary>See how a respondent reviews their answers on a phone</summary>

<img src="docs/media/answer-review.en.png" width="300" alt="The review screen shows the selected choice, “Could be better”, and a written request for directions. Each answer can be edited before submission.">

</details>

### Publish a local survey online

In the author preview, choose **发布到 Goodwen，获取公网链接** (publish to Goodwen). On first connection, check which surveys will be saved to your personal workspace, then sign in and authorize Goodwen. Once the owner or an admin approves the survey on the website, return to the preview and choose **我已审核，获取链接** (get the link after review). [Illustrated publishing steps](docs/media/publish-guide.en.svg)

Earlier responses stay on the original computer. To import a batch, check its destination workspace, published version and response count, then confirm.

## Guides and source

- The [illustrated local guide (Chinese)](docs/guide.md) includes screenshots, terminal commands and upgrade instructions. For online results, see the [response analysis guide](https://goodwen.cc/help/read-and-analyze?lang=en).
- The local runtime and sample survey live in [skills/goodwen](skills/goodwen/). The [ChatGPT](packages/chatgpt/), [WorkBuddy](packages/workbuddy/) and [Doubao](packages/doubao/) packages share the online workflow and use separate client settings.
- For each release, GitHub Actions builds, verifies and publishes three local installers and submission ZIPs for [ChatGPT](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-chatgpt.zip), [WorkBuddy](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-workbuddy.zip) and [Doubao](https://github.com/goodwen-cloud/goodwen/releases/latest/download/goodwen-doubao.zip). Maintainers submit each ZIP for platform review separately.
- To build from source, use Python 3.12. [Build instructions (Chinese)](docs/build-plan.md) · [Latest release](https://github.com/goodwen-cloud/goodwen/releases/latest) · [SHA-256 checksums](https://github.com/goodwen-cloud/goodwen/releases/latest/download/SHA256SUMS)

[Apache-2.0 license](LICENSE) · [Third-party notices](NOTICE)
