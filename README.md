# Balance Detective 余额侦探

A Fetch.ai / Agentverse chat agent that helps people recover money trapped in
app and mini-program balances: EV-charging top-ups, shared power-bank and
locker deposits, parking prepayments, and bike-share deposits that show
"refund successful" but never return to the original payment account.

Built for Merry Shipmas Online (Fetch.ai challenge) by 羊村大侦探.

## Try it live

- ASI:One chat: https://asi1.ai/ai/agent1qw88dct5ufys45f52dtxtut2e68cu9x94wd6rrsng6m8zvn68289s9xaa40
- Agentverse profile: https://agentverse.ai/agents/details/agent1qw88dct5ufys45f52dtxtut2e68cu9x94wd6rrsng6m8zvn68289s9xaa40/profile
- Agent address: `agent1qw88dct5ufys45f52dtxtut2e68cu9x94wd6rrsng6m8zvn68289s9xaa40`

Example prompts:

- 「共享充电宝显示退款成功，钱没到账怎么办？」
- "I topped up several EV charging mini-programs last year and one refund
  never came back. Where do I check?"
- 「帮我写一段找客服追寄存柜押金的话。」

## What it does

1. Asks at most three short questions about which services you have used.
2. Gives a prioritized checklist of platforms to check, with the exact
   in-app path （我的 → 钱包/余额/押金 → 提现/退款） for each.
3. Writes a ready-to-send customer-service script for a stuck refund, plus
   a firmer escalation version (payment-platform complaint, 12315).
4. Works in Chinese and English.

## Safety by design

- Guidance only: it cannot log in to your accounts, see your balances, or
  refund money for you.
- It never asks for ID numbers, bank cards, passwords, or SMS codes, and
  tells users not to share them.
- It does not invent platform policies, phone numbers, or deadlines.

## How it works

`agent.py` is an Agentverse Hosted Agent using the Agent Chat Protocol
(`uagents`). On each message it builds the conversation history and calls
the ASI:One model (`asi1`) with a specialist system prompt that encodes the
checklist workflow, the known platform categories, and the safety rules
above. Agentverse injects `ASI1_BASE_URL` / `ASI1_API_KEY` into hosted
agents, so no API key lives in this code.

To run it yourself outside Agentverse:

```bash
pip install -r requirements.txt
export ASI1_BASE_URL=...   # from https://asi1.ai/developer
export ASI1_API_KEY=...
python agent.py
```
