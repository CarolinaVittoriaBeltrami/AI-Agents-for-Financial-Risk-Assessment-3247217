# Reflection

**Carolina Vittoria Beltrami | 20595 Business Analytics**

I initially believed that the main challenge in developing effective AI agents was providing clear and precise instructions. With good prompt engineering, I expected agents to work autonomously and efficiently within a defined task. I therefore compared a supervised workflow, two autonomous analysts and a critical auditor on a financial problem. I supervised the workflow stage by stage: the agent proposed, I reviewed, decided and authorized each step. My starting assumption was that a carefully specified protocol would provide the foundation for reliable analysis.

The turning point came during an initial isolation check. Despite explicit instructions about independent work and restricted access, the account could read a harmless test file outside the intended workspace. This did not demonstrate that the agent had accessed prohibited information; it showed that instructions could not enforce the boundary. I responded by using separate Windows accounts and workspaces, configuring read and write permissions, separating development inputs from test outcomes, and checking access restrictions. Those checks covered particular paths and channels, not complete isolation. I learned to distinguish prompt engineering from context and environment engineering: the system needed to support and test the independence requested in the instructions.

This changed how I planned the project. Preparing the environment and protocol required more time than I had anticipated before modelling could begin. I came to see preparation as necessary analytical work. Clear directories, structured inputs and decision logs helped organize subsequent stages. Token allowances and limited context also influenced how I divided sessions and preserved project state, although I did not measure any resulting time or token savings.

Once the environments were prepared, A and B performed substantial autonomous analysis, but completing a task did not guarantee correctness. A's scripts needed stronger checks before freezing. Later, inconsistent handling of probabilities equal to risk-group boundaries required a diagnostic correction without changing predictions. B also required corrections during development. Introducing C added scrutiny, but its criticisms still needed evidence: an accusation about B's validation was withdrawn after code inspection, and narrative comparison tables required correction. I learned to ask what a check actually established, who performed it and whether an error affected predictions, diagnostics or documentation, rather than accepting a statement that everything was complete.

Anthropic's discussion of context engineering [1] and Huyen's account of agents, tools and environments [2] now connect to concrete choices I faced. Prompts define objectives; context supplies relevant information; permissions constrain actions; verification tests claims. In future, I would establish access checks, logging and output contracts before analysis and reserve time to scrutinize the auditor. Building reliable agents means designing a system in which autonomy remains accountable through evidence and human judgement.

**References**

[1] Anthropic (2025). [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).

[2] Huyen, C. (2025). [Agents](https://huyenchip.com/2025/01/07/agents.html).
