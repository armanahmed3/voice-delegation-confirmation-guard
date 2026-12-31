# LinkedIn post — voice-delegation-confirmation-guard (attach social-card.png)

Full-duplex voice agents went open this week: Ant Group open-sourced LLaDA3.0-Live on 28–29 Dec (Apache-2.0) — it listens while speaking and delegates to a background agent. Self-reported task-delegation score: 53.0% Pass@1 on Full-Duplex-Bench v3, argument accuracy 60.5% (pondero.ai daily brief 2026-12-30; hangingcontext.com 2026-12-30). MiniCPM-o 5.5 was open-sourced on 29 Dec too (OpenBMB, Apache-2.0).

At 60.5% argument accuracy, a delegated task must never act on an unconfirmed name, date or number. So I built the confirmation gate.

Built: voice-delegation-confirmation-guard — audit a voice-agent delegation trace before you trust it.

What it checks:
• Delegated task acted on unconfirmed name/date/number
• Mid-task user revision received but not applied
• No read-back confirmation from the caller
• Sensitive action delegated without explicit confirmation
• No completion report back to the caller
• Stale instruction version executed
• 0–100 safety score, SAFE / REVIEW / UNSAFE, CI exit codes

The bundled fictional trace — a clinic booking on an unconfirmed name and date, the caller's date correction ignored, no read-back, no completion report, stale instructions — scores 0/100 UNSAFE. A fully confirmed trace scores 100 SAFE.

14 tests passing, Python stdlib only, no API keys.

GitHub: https://github.com/armanahmed3/voice-delegation-confirmation-guard
Live demo: https://huggingface.co/spaces/flexfitfury9/voice-delegation-confirmation-guard

I build AI receptionists, chatbots, voice agents and agent tooling for clinics and service businesses, and I'm open to remote AI roles and client projects. Building a voice agent that delegates? Message me.

#VoiceAI #AIAgents #VoiceAgents #AgentSafety #BuildInPublic
