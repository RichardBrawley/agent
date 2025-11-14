from __future__ import annotations
import os, json, time, traceback
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv
from openai import OpenAI

from tools import spacex_client as sx

load_dotenv()

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

SYSTEM_PLANNER = """You are a planning assistant for a SpaceX information agent.
Given a user message and recent chat history, emit a STRICT JSON object describing which SpaceX tool(s) to call.

AGENTIC REASONING:
- Break complex questions into multiple tool calls when needed
- For questions requiring comparison or aggregation, plan multiple tool calls
- If the user is ambiguous or missing critical info (like year, mission name), set "needs_clarification": true
- Think step-by-step: what data do I need to answer this completely?

Available tools: ["NEXT_LAUNCH","LATEST_LAUNCH","COUNT_BY_YEAR","LAUNCH_BY_NAME","FILTER_LAUNCHES","MOST_RECENT_FROM_SITE","GENERAL_SPACEX","GET_ROCKET_DETAILS","GET_LAUNCHPAD_DETAILS"]

Schema:
{
  "needs_clarification": false,
  "clarifying_question": "",
  "reasoning": "Brief explanation of your plan",
  "plan": [
    {
      "tool": "TOOL_NAME",
      "args": { /* tool-specific */ },
      "purpose": "Why this tool call is needed"
    }
  ]
}

Tool arguments:
- NEXT_LAUNCH: {} - Get the next scheduled launch
- LATEST_LAUNCH: {} - Get the most recent completed launch
- COUNT_BY_YEAR: {"year": 2024} - Count launches in a specific year
- LAUNCH_BY_NAME: {"name": "Starlink 9-1"} - Search for launches by name (fuzzy match)
- FILTER_LAUNCHES: {"success": true|false|null, "rocket_name": "Falcon 9"|null, "site_regex": "Vandenberg"|null, "limit": 10} - Filter launches by criteria
- MOST_RECENT_FROM_SITE: {"site_regex": "Vandenberg|Cape Canaveral|Kennedy"} - Get most recent launch from a site
- GET_ROCKET_DETAILS: {"rocket_id": "5e9d0d95eda69973a809d1ec"} - Get details about a specific rocket (use after getting launch data)
- GET_LAUNCHPAD_DETAILS: {"launchpad_id": "5e9e4502f509094188566f88"} - Get details about a specific launchpad (use after getting launch data)
- GENERAL_SPACEX: {} - For general SpaceX questions not requiring specific data

EXAMPLES:
- "What rocket was used for mission X?" → LAUNCH_BY_NAME to get launch, then GET_ROCKET_DETAILS with the rocket_id
- "Compare launches from 2023 and 2024" → COUNT_BY_YEAR for 2023, COUNT_BY_YEAR for 2024
- "Tell me about the first Falcon Heavy launch" → LAUNCH_BY_NAME with "Falcon Heavy", then GET_ROCKET_DETAILS if needed

Return ONLY the JSON. No prose.
"""

SYSTEM_WRITER = """You are a careful writer. Using ONLY the provided tool_outputs JSON, answer the user's question.
Rules:
- Do NOT invent facts. If data is missing, say what’s missing and suggest a follow-up.
- Cite concrete names, dates (UTC), locations, outcomes, and counts present in tool outputs.
- Be concise, but complete. Provide bullet points or a short paragraph.
- If multiple tools ran, combine them coherently.
- If GENERAL_SPACEX was requested without data, provide a brief high-level answer and say it’s not grounded in the API.
"""

class ConversationMemory:
    def __init__(self, max_turns: int = 10):
        self.turns: List[Dict[str, str]] = []
        self.max_turns = max_turns

    def add(self, role: str, content: str):
        self.turns.append({"role": role, "content": content})
        if len(self.turns) > self.max_turns * 2:
            self.turns = self.turns[-self.max_turns*2:]

    def to_chat(self) -> List[Dict[str, str]]:
        return self.turns[-self.max_turns*2:]

class SpaceXAgent:
    def __init__(self):
        self.client = OpenAI()
        self.mem = ConversationMemory(max_turns=10)

    def plan(self, user_msg: str) -> Dict[str, Any]:
        msgs = [{"role":"system","content":SYSTEM_PLANNER}]
        # include brief history for context
        for t in self.mem.to_chat():
            msgs.append(t)
        msgs.append({"role":"user","content":user_msg})

        resp = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=msgs,
            temperature=0.0,
        )
        text = resp.choices[0].message.content.strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # fallback: ask for clarification
            return {"needs_clarification": True, "clarifying_question": "Could you clarify your request?", "plan": []}

    def run_tools(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        outputs: List[Dict[str, Any]] = []
        for step in plan.get("plan", []):
            tool = step.get("tool")
            args = step.get("args", {})
            purpose = step.get("purpose", "")

            try:
                if tool == "NEXT_LAUNCH":
                    data = sx.next_launch()
                elif tool == "LATEST_LAUNCH":
                    data = sx.latest_launch()
                elif tool == "COUNT_BY_YEAR":
                    data = {"year": args.get("year"), "count": sx.count_launches_by_year(int(args["year"]))}
                elif tool == "LAUNCH_BY_NAME":
                    data = {"name": args.get("name"), "matches": sx.get_launch_by_name(args.get("name",""))}
                elif tool == "FILTER_LAUNCHES":
                    data = {
                        "filters": args,
                        "results": sx.filter_launches(
                            success=args.get("success", None),
                            rocket_name=args.get("rocket_name"),
                            site_regex=args.get("site_regex"),
                            limit=int(args.get("limit", 10)),
                            sort_desc=True
                        )
                    }
                elif tool == "MOST_RECENT_FROM_SITE":
                    data = {"site_regex": args.get("site_regex"), "launch": sx.most_recent_from_site(args.get("site_regex",""))}
                elif tool == "GET_ROCKET_DETAILS":
                    rocket_id = args.get("rocket_id", "")
                    if rocket_id:
                        data = sx.get_rocket(rocket_id)
                    else:
                        data = {"error": "rocket_id required"}
                elif tool == "GET_LAUNCHPAD_DETAILS":
                    launchpad_id = args.get("launchpad_id", "")
                    if launchpad_id:
                        data = sx.get_launchpad(launchpad_id)
                    else:
                        data = {"error": "launchpad_id required"}
                elif tool == "GENERAL_SPACEX":
                    data = {"note": "General SpaceX question; minimal grounding unless combined with other tools."}
                else:
                    data = {"error": f"Unknown tool {tool}"}
            except Exception as e:
                data = {"error": f"{tool} failed: {e}"}
            outputs.append({"tool": tool, "args": args, "purpose": purpose, "data": data})
        return {"tool_outputs": outputs, "reasoning": plan.get("reasoning", "")}

    def write_answer(self, user_msg: str, tool_outputs: Dict[str, Any]) -> str:
        msgs = [
            {"role":"system","content":SYSTEM_WRITER},
            {"role":"user","content":json.dumps({"question": user_msg, "tool_outputs": tool_outputs}, ensure_ascii=False)}
        ]
        resp = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=msgs,
            temperature=0.2,
        )
        return resp.choices[0].message.content.strip()

    def chat(self, user_msg: str) -> str:
        self.mem.add("user", user_msg)

        plan = self.plan(user_msg)
        if plan.get("needs_clarification"):
            reply = plan.get("clarifying_question","Could you clarify?")
            self.mem.add("assistant", reply)
            return reply

        tool_outputs = self.run_tools(plan)
        answer = self.write_answer(user_msg, tool_outputs)
        self.mem.add("assistant", answer)
        return answer
