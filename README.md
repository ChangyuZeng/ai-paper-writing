# AI Paper Writing · v0.1.0

AI 论文写作与配图审查。默认中文反馈、英文论文文本，可指定语言。请由作者复核建议。
Review ML claims, prose, figures and captions. Request English feedback if preferred. Authors should verify edits.

## Install / 安装

[下载并解压 / Download and extract ZIP](https://github.com/ChangyuZeng/ai-paper-writing/releases/download/v0.1.0/ai-paper-writing-0.1.0.zip)

在解压后的项目根目录运行。Run from the project root in a POSIX shell. Existing installs are left untouched.

```sh
dest="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$dest" && mkdir "$dest/ai-paper-writing" && cp -R ai-paper-writing/. "$dest/ai-paper-writing/"
```

新开 Codex 会话，附上原稿或图表。Start a new session and attach your draft or figure. For manual use, open [SKILL.md](ai-paper-writing/SKILL.md) and follow its relative links.

```text
$ai-paper-writing 请改写所附摘要，保留 LaTeX，单列证据不足的主张。
$ai-paper-writing Review Figure 2 against the attached table and draft an English caption. Explain in English.
```

## Attribution and license / 署名与许可

改编者 · Adaptation by ChangyuZeng.

Adapted from two guides by [Zhuang Liu](https://liuzhuang13.github.io/) (liuzhuang13), Zhuang Liu Lab @ Princeton University, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) · a5977531beadef318079e446663279f99b07744d
- [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide/tree/fe165c7f57435746b57cd152ecc771f93e936ebd) · fe165c7f57435746b57cd152ecc771f93e936ebd

重组并改写为中文工作流，新增证据核对、图文一致性检查和虚构教学案例。This independent adaptation reorganizes and paraphrases the guidance, adding evidence checks, cross-checks and original fictional examples. No endorsement implied. Upstream illustrations, code, templates and separately credited materials are excluded. Writing Guide acknowledges Simon Peyton Jones, Bill Freeman, Jitendra Malik, Jia-Bin Huang and Andrej Karpathy.

This adaptation is licensed under CC BY 4.0 and provided without warranties. Retain credit, link the license and indicate changes when sharing.

[Full license](ai-paper-writing/LICENSE) · [Installed credits](ai-paper-writing/NOTICE.md)
