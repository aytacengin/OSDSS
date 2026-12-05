# Managing the project on GitHub

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.ar.md)

</div>

GitHub stores the source, changes, tests and project conversations. **Code** holds files and the welcome page; **Issues** holds bugs, proposals, questions and test reports; **Pull requests** proposes code changes; **Actions** shows automatic checks; **Releases** describes selected versions; **Commits** records changes.

Reply in the comment box of the relevant issue so the conversation stays together. Identify the kind of request, ask for the revision, environment, model/firmware and observed result when needed, and do not call an unreviewed report confirmed. Add appropriate labels. For a fix, share its commit or PR and close the issue once the result justifies it. [Reply drafts](reply-templates.md) are starting points, not automatic messages. An assistant can explain or draft a response; explicitly authorize it to send a particular response to a particular issue. This project does not install an auto-reply or monitoring bot.

Contributors fork, clone, make a branch and open a PR. Review the description, diff and checks, request revisions if needed, then merge. A PR never automatically overwrites the main project; contributors do not need your password or administrator access.

In **Actions → Offline tests**, green means the specified offline checks passed, red means a failure and an in-progress run has no final result. They do not attach to a real drone. Hardware reports are separate. The language job runs first; every affected page must keep its five translations current.

Versions such as `0.1.0`, `0.1.1` and `0.2.0` can distinguish an early increment, a fix and a larger change. `1.0.0` should represent a sufficiently stable API/scope, not universal drone support. `0.1.0.dev0` currently marks development; no stable release exists. Not every commit needs a release.

Start with one model and one focused operation. Track work openly, give newcomers clear tasks, and build trust through working code, reproducible setup and useful replies.
