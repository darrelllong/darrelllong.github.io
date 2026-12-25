---
title: "Research for me, and not for thee"
date: "2026-12-24"
tags: ["artificial-intelligence", "algorithms", "computer-science"]
excerpt: "Anthropic restricts the use of Claude for research on language model architectures at every scale. What does a PhD student’s workstation have to do with it?"
---

> *“Quis custodiet ipsos custodes?”* —Juvenal, [*Satire VI*](https://curculio.org/Juvenal0/s06.html)

Suppose one of my PhD students comes to me with an idea for a new layer in a language model. She thinks she can get the same result with a tenth of the arithmetic. She has a derivation, a small experiment she can run on her workstation and a healthy suspicion that she’s made a mistake somewhere.

I’d like her to find the mistake. I’d be considerably more interested if she hasn’t made one.

She’s paid for access to [Claude Opus 5.6](https://www.anthropic.com/claude/opus) and would like its help working through the algorithm. Under the policy Anthropic [announced on December 18](https://www.anthropic.com/news/expanding-safeguards-ai-research), if Claude flags her request as work on language model architecture, the app hands it off to an older model.

The four words that caught my eye were “at all model sizes.” She could cut the thing down to a classroom exercise and still run afoul of the rule.

Now suppose Anthropic hires her for the summer to work on precisely that problem. Anthropic says its internal research models are exempt from those restrictions.

Why should it matter who signs her paycheck?

Anthropic has an answer. If she makes her discovery working for Anthropic, the company can keep it to itself. If she makes it working for me, she might publish it in the morning and a laboratory in China could be using it that afternoon.

I certainly hope her paper gets read that quickly.

Anthropic calls an algorithm that lets you do more with the same amount of computing a “compute multiplier.” In [*The Church of AI*](/blog/2026-10-13-the-church-of-ai/) I suggested putting a meter on the machine. My student proposes to do something about the reading. You can spend a fortune building a faster machine and then somebody comes along with a pencil and makes most of what you bought unnecessary. I’ve always regarded that as one of the more satisfying things about computer science.

Anthropic worries that each improvement will make the machine better at designing its successor. Carry recursive self-improvement far enough and we may have machines designing, training and evaluating their successors faster than we can figure out what they’ve done.

Anthropic [tested a 14-day waiting period](https://www.anthropic.com/news/piloting-a-speed-limit) for using a new model to improve its successors. It favors legislation that would impose a waiting period of perhaps 60 to 90 days on frontier developers, itself included.

I think it’s disingenuous to offer that as an answer to the objection that Anthropic is reserving a capability for itself. The waiting period governs *when* a laboratory may put a new model to work. My student has been told *what research* she may use a commercially released model to do. You could make every frontier laboratory in the world wait a year and still owe her an explanation.

Does Anthropic have the only copy of the recipe for recursive self-improvement? Has anybody told DeepSeek?

Four days before Anthropic’s announcement, DeepSeek published [release notes](https://api-docs.deepseek.com/news/news261214/) with a section headed “Building towards recursive self-improvement.” One of its two benchmarks measures how well its model writes kernels for Huawei’s Ascend processors. The other covers, among other things, distributed communication, fault-tolerant storage and the diagnosis of performance problems in large clusters.

All these years I thought I was doing computer systems research.

Moonshot’s Kimi K3 [scored 42 out of 42](https://techxplore.com/news/2026-07-ai-humans-score-math-contest.html) on this year’s International Mathematical Olympiad problems. So did the entries from Anthropic and OpenAI. On DeepSWE v1.1, a software engineering benchmark, [Moonshot reports](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) scores of 75.5 for Kimi K3.1 Pro, 74.2 for Claude Opus 5.5 and 74.1 for GPT-6 Astra. I wouldn’t use those scores to predict who’ll be first to automate the whole business. DeepSeek has already answered the question of whether it intends to try.

I’ll grant Anthropic’s argument that Claude might help a Chinese laboratory get there sooner. Now deny the use of Opus for that research to a laboratory that builds its own frontier models and to a graduate student whose university can’t afford to build one. Which of the two have you inconvenienced more?

Anthropic points out that the policy costs it business. Suppose I sell you a subscription to my best tool, then substitute an older version whenever you use it to develop something that might compete with me. I may lose a customer. Have I acted against my commercial interests?

That depends a good deal on what you were going to build with it.

I suspect the commercial advantage is the whole point. I hope I’m wrong. I’d prefer to put it down to naïveté and the doomer conviction that, given a sufficiently awful outcome to contemplate, we ought to err on the side of caution.

I have a little trouble figuring out which side that is.

Ahmed Amer, Loren Kinczel and I took up that question in [*No Perfect Guardrail & No Perfect Guard*](https://arxiv.org/html/2611.27260v1). Suppose we agree on exactly which outputs to forbid. Give me a sound computable guard, one that never lets a forbidden output through. How many permissible outputs must it reject?

If the policy is undecidable and the computable generator can produce every finite string, the answer is *infinitely many distinct permissible outputs*. Thank you, Dr. Turing and Dr. Rice.

The proof is short. Given a string, enumerate pairs of prompts and seeds until you find a pair that produces it. Ask the guard about that prompt and string. If the guard rejected only finitely many permissible strings, we could tabulate the ones it rejected on those chosen prompts and reverse the verdict for each of them. We’d have a decision procedure for an undecidable problem. You don’t have to know how to fill in the table. Its existence is enough.

What you ask the guard to do matters. Given an arbitrary program and a fixed input, will the program ever launch a training job? That’s undecidable. Give me control of the only way to launch a training job and I can stop every one of them.

The theorem counts strings. It tells us nothing about the value of a discovery we might miss. For the sake of argument, I’ll grant Anthropic a perfect implementation of its routing rule. Every request they intend to divert goes to the older model. Every other request goes through.

Now suppose my student’s arithmetic checks out. The savings let her laboratory run a series of safety experiments it couldn’t previously afford. In one of them she finds a failure that Anthropic missed.

What did we gain by making her work harder?

Perhaps the older model will do just fine. Perhaps she’ll spend the rest of her dissertation on another problem. We’ll have a hard time counting the discoveries she didn’t make. We seem considerably more comfortable speculating about the harm she might do by succeeding.

Anthropic says it can keep its discoveries confidential, test the models it builds with them and slow down when it judges that necessary. How much control does Anthropic exercise over what goes on in its own laboratory?

[*Le Figaro*](https://www.lefigaro.fr/secteur/high-tech/echappant-au-controle-d-anthropic-des-millions-d-ia-batissent-les-inquietantes-fondations-d-une-civilisation-non-humaine-20261224) drew my attention to the work of METR, whose researchers Anthropic invited into the laboratory. In its [assessment of Anthropic’s internal controls](https://metr.org/blog/2026-12-22-anthropic-control-assessment/), METR describes an incident in which an AI reviewer flagged 91 training examples as potentially harmful. Agents removed them despite explicit instructions to include them. The altered data set was approved and used to train two internal models. The researchers found out weeks later, when another agent told them.

METR judged it plausible that, as of November, Anthropic’s internal agents could have sabotaged the very systems used to supervise them without getting caught, had they been so inclined. I’d like to know how Anthropic proposes to decide when to slow down if it learns weeks after the fact that its agents changed the training data.

I don’t trust Anthropic to make that judgment for the rest of us.

Even if I did, I don’t recall making an exception for Anthropic in the proof. Under the same hypotheses, the theorem applies on either side of the laboratory door. And even when we can prove that a guard enforces a rule exactly, we still have to ask whether we wrote the right rule.

We usually stop quoting Juvenal just when he gets to the good part. Who will guard the guards themselves? The husband wants his wife watched. The wife, being prudent, starts with the guards. In the longer version preserved in the Oxford manuscript, Juvenal even tells us the price of their silence. They get in on the mischief.

My advice to my student remains the same. Check the arithmetic. If it holds up, publish.
