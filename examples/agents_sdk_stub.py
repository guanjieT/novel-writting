"""Optional example showing where Agents SDK handoff can sit.

This project uses Responses API directly for the runnable starter because it keeps
control-flow obvious. If you want traceable multi-agent handoff, move the planner,
writer, and editor roles into the OpenAI Agents SDK and keep the same tool/RAG
contracts used here.
"""
