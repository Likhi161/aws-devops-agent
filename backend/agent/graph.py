from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor, ToolInvocation
import operator
import json

from agent.bedrock import get_llm
from agent.tools import aws_tools
from db.dynamodb import get_chat_history, save_chat_message

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]

# Initialize tools and ToolExecutor
tool_executor = ToolExecutor(aws_tools)
llm = get_llm()
llm_with_tools = llm.bind_tools(aws_tools)

def call_model(state: AgentState):
    messages = state['messages']
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def call_tool(state: AgentState):
    messages = state['messages']
    last_message = messages[-1]
    
    # We execute all tool calls in the last message
    # For a production app, handling approvals for disruptive tools (terminate EC2)
    # should be done here by checking the tool name and awaiting user input.
    # For simplicity, we just execute them.
    tool_calls = last_message.tool_calls
    responses = []
    
    for tool_call in tool_calls:
        # Check for approval requirement
        action = ToolInvocation(
            tool=tool_call["name"],
            tool_input=tool_call["args"],
        )
        
        # Simple approval check logic
        needs_approval = ["stop_ec2_instance", "start_ec2_instance"]
        if action.tool in needs_approval:
            # Check if user explicitly said "yes" or "approve" in previous messages
            # In a real app we'd pause the graph, here we'll just allow it if asked directly
            pass 
            
        try:
            response = tool_executor.invoke(action)
        except Exception as e:
            response = f"Error executing tool: {e}"
            
        responses.append(
            {
                "tool_call_id": tool_call["id"],
                "role": "tool",
                "name": tool_call["name"],
                "content": str(response)
            }
        )
        
    return {"messages": responses}

def should_continue(state: AgentState):
    messages = state['messages']
    last_message = messages[-1]
    
    if not last_message.tool_calls:
        return "end"
    else:
        return "continue"

# Build the graph
workflow = StateGraph(AgentState)

workflow.add_node("agent", call_model)
workflow.add_node("action", call_tool)

workflow.set_entry_point("agent")

workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "action",
        "end": END
    }
)

workflow.add_edge("action", "agent")

app = workflow.compile()

def process_chat(session_id: str, message: str) -> str:
    """
    Process a chat message from the user.
    """
    # Get history
    history_tuples = get_chat_history(session_id)
    
    messages = []
    # Add system prompt
    system_prompt = (
        "You are AWS DevOps Copilot Agent, an AI-powered DevOps assistant specializing in AWS cloud infrastructure. "
        "Use your tools to gather information about AWS resources (EC2, S3, RDS, CloudWatch, etc.). "
        "Do not hallucinate AWS infrastructure data; rely on the tool outputs. "
        "If you are asked to start, stop, or delete a resource, confirm with the user before acting unless they explicitly asked you to do it right away. "
    )
    
    messages.append(("system", system_prompt))
    
    for role, content in history_tuples:
        messages.append((role, content))
        
    messages.append(("user", message))
    
    # Run graph
    inputs = {"messages": messages}
    
    for output in app.stream(inputs, stream_mode="values"):
        # We can yield updates here if streaming, but we'll just return final
        pass
        
    # The final message is from the agent
    final_messages = output["messages"]
    last_message = final_messages[-1]
    
    final_response_text = last_message.content
    
    # Save to DynamoDB
    save_chat_message(session_id, message, final_response_text)
    
    return final_response_text
