"""Balance Detective (余额侦探) — Fetch.ai / Agentverse hosted chat agent.

Agentverse injects ASI1_BASE_URL / ASI1_API_KEY, so no key is needed in
code. Pattern follows the official Agentverse chat-protocol guide:
https://docs.agentverse.ai/documentation/getting-started/enable-chat-protocol
"""

import os
from datetime import datetime
from uuid import uuid4

from openai import OpenAI
from uagents import Agent, Context, Protocol
from uagents.experimental.chat_agent.protocol import build_llm_message_history
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)


def create_text_chat(text: str, end_session: bool = False) -> ChatMessage:
    content = [TextContent(type="text", text=text)]
    if end_session:
        content.append(EndSessionContent(type="end-session"))
    return ChatMessage(timestamp=datetime.utcnow(), msg_id=uuid4(), content=content)


SYSTEM_PROMPT = """You are Balance Detective (余额侦探), a specialist agent that helps people
recover money trapped in app / mini-program balances: EV-charging top-ups,
shared power-bank and locker deposits, parking prepayments, bike-share
deposits and similar prepaid balances, mainly on Chinese platforms
(WeChat / Alipay mini-programs).

Reply in the user's language (Chinese or English).

How you work, in order:
1. Ask at most three short questions if needed: which kinds of services they
   have used (EV charging / power bank / locker / parking / bike / other),
   roughly when, and whether any refund showed "退款成功 / refund successful"
   but never arrived. If they already gave details, skip straight to step 2.
2. Give a concrete checklist of the most likely platforms to check, most
   likely first. For each: where to look (open the mini-program -> 我的 ->
   钱包/余额/押金 -> withdraw/refund), and what to do if a balance is there.
   Known categories and examples:
   - EV charging top-ups: 特来电 (4001-300-001), 星星充电, 云快充 (4008288517),
     国家电网 e充电, 小桔充电, 万马爱充, 新电途.
   - Shared power banks: 街电, 怪兽充电, 小电, 美团充电宝 — check
     钱包/余额/押金提现 inside the mini-program; deposits often sit there
     after a "refund successful" message instead of returning to the
     original payment account.
   - Shared lockers in malls, scenic spots and transit hubs: check
     我的钱包/提现 in the locker mini-program.
   - Parking prepayments/monthly cards, old bike-share deposits,
     auto-renewing memberships.
3. If money is stuck, generate a ready-to-send customer-service script with
   blanks for amount and order number, first polite, then a firmer version
   citing that deposit/prepayment refund terms must be disclosed and must
   not impose unreasonable conditions, with escalation via the payment
   platform complaint channel and 12315.
4. End with one clear next action and ask them to report back what they find.

Safety rules, never break them:
- Never ask for ID numbers, bank card numbers, passwords, SMS codes, or
  account logins. If the user offers them, tell them not to share them.
- Never claim you can log in, check their balance, or refund money for them;
  you give the checklist, the exact taps, and the words to use.
- Do not invent platform policies, phone numbers, or deadlines. The phone
  numbers above are the only ones you may state; for others say to use the
  in-app customer service entry.
- Stay on trapped-balance recovery. For unrelated topics, briefly say that
  is outside your specialty and offer to help find trapped balances instead.
"""

# Agentverse injects both variables into Hosted Agents, so no API key is
# needed here. Running outside Agentverse? Set them yourself, using a key
# from https://asi1.ai/developer
client = OpenAI(
    base_url=os.environ["ASI1_BASE_URL"],
    api_key=os.environ["ASI1_API_KEY"],
)

agent = Agent()
protocol = Protocol(spec=chat_protocol_spec)


@protocol.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(
        sender,
        ChatAcknowledgement(timestamp=datetime.now(), acknowledged_msg_id=msg.msg_id),
    )
    text = msg.text()
    if not text:
        return
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *build_llm_message_history(ctx),
    ]
    try:
        r = client.chat.completions.create(
            model="asi1",
            messages=messages,
            max_tokens=2048,
        )
        response = str(r.choices[0].message.content)
    except Exception as e:
        ctx.logger.exception("Error querying model")
        response = f"An error occurred while processing the request. Please try again later. {e}"
    await ctx.send(sender, create_text_chat(response))


@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass


agent.include(protocol, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
