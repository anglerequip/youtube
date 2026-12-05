"""The learning loop: every video makes the next one better (Caesar, 2026-12-05).

Built from how published self-improving video agents work (Reflexion, CineForge, VQQA, SPIRAL; see
docs/LEARNING_LOOP.md): a separate critic, an objective check layer, a lesson memory that the next run reads
before it starts, lessons promoted only when they recur, and feedback from real audience numbers.

    brief    -> before scripting/building: the lessons and audience findings that apply
    check    -> after the render: objective checks on the final MP4 (and its package)
    packet   -> independent AI review packet (max two rounds, then deliver)
    reflect  -> after delivery: record the episode, count repeat failures, propose new lessons
    stats    -> daily in GitHub Actions: real views, likes, retention, turned into insights
"""
