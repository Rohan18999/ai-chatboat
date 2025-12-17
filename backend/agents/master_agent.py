"""
Master Agent: Orchestrates the workflow using LangGraph.
"""
from langgraph.graph import StateGraph, END
# Note: If import fails, try: from langgraph.graph.graph import StateGraph, END
from agents.state import AgentState
from agents.worker_agents import sales_agent, verification_agent, underwriting_agent, sanction_agent
from models.schemas import AgentType, LoanStatus
from models.mock_data import get_customer
# Master agent doesn't use LLM directly - it only orchestrates worker agents
# Removed unused OpenAI imports


def master_agent(state: AgentState) -> AgentState:
    """
    Master Agent: Routes to appropriate worker agent based on workflow state.
    """
    # Identify customer if not already done
    if not state.get("customer"):
        customer_name = state.get("customer_name")
        if customer_name:
            state["customer"] = get_customer(customer_name)
        else:
            # Try to extract customer name from message (simple demo logic)
            # In production, this would come from session/auth
            state["customer"] = get_customer("Rajesh Kumar")  # Default for demo
    
    # Determine next agent based on current state
    current_agent = state.get("current_agent", AgentType.MASTER)
    next_agent = state.get("next_agent")
    loan_application = state.get("loan_application")
    status = state.get("status", LoanStatus.PENDING)
    current_message = state.get("current_message", "").lower()
    
    # Check if user wants to modify terms (after verification/offer)
    if current_agent == AgentType.VERIFICATION and next_agent is None:
        # Check if user wants to modify tenure
        import re
        if any(word in current_message for word in ['modify', 'change', 'extend', 'update', 'revise', 'different']):
            # Extract tenure modification
            tenure_match = re.search(r'(\d+)\s*(?:years?|yr)', current_message)
            if tenure_match:
                # User wants to modify tenure, go back to verification to recalculate
                state["next_agent"] = AgentType.VERIFICATION
                return state
        elif any(word in current_message for word in ['yes', 'accept', 'ok', 'okay', 'confirm', 'proceed']):
            # User accepted offer, proceed to underwriting
            state["next_agent"] = AgentType.UNDERWRITING
            return state
    
    # If next_agent is already set by previous agent, use it
    if next_agent is not None:
        # Don't override - let the workflow continue
        return state
    
    # Routing logic (only if next_agent is not set)
    if current_agent == AgentType.MASTER:
        # Start with sales
        state["next_agent"] = AgentType.SALES
        state["current_agent"] = AgentType.SALES
    elif current_agent == AgentType.VERIFICATION:
        # After verification, if no next_agent set, wait for user response
        state["next_agent"] = None
    elif current_agent == AgentType.SANCTION:
        # End after sanction
        state["next_agent"] = None
    # For SALES and UNDERWRITING, they set their own next_agent
    
    return state


def should_continue(state: AgentState) -> str:
    """
    Determines which node to execute next in the graph.
    """
    next_agent = state.get("next_agent")
    current_agent = state.get("current_agent")
    
    # Debug logging
    print(f"[should_continue] Current agent: {current_agent}, Next agent: {next_agent}")
    
    if next_agent is None:
        print("[should_continue] No next agent, ending workflow")
        return "end"
    
    # Handle all agent types directly
    if next_agent == AgentType.SALES:
        print("[should_continue] Routing to sales node")
        return "sales"
    elif next_agent == AgentType.VERIFICATION:
        print("[should_continue] Routing to verification node")
        return "verification"
    elif next_agent == AgentType.UNDERWRITING:
        print("[should_continue] Routing to underwriting node")
        return "underwriting"
    elif next_agent == AgentType.SANCTION:
        print("[should_continue] Routing to sanction node")
        return "sanction"
    
    # Handle string values for backward compatibility
    if isinstance(next_agent, str):
        next_agent_lower = next_agent.lower()
        if next_agent_lower == "sales":
            return "sales"
        elif next_agent_lower == "verification":
            return "verification"
        elif next_agent_lower == "underwriting":
            return "underwriting"
        elif next_agent_lower == "sanction":
            return "sanction"
    
    print(f"[should_continue] Unknown next_agent: {next_agent} (type: {type(next_agent).__name__}), ending workflow")
    return "end"


def create_agent_graph():
    """
    Create the LangGraph workflow.
    """
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("master", master_agent)
    workflow.add_node("sales", sales_agent)
    workflow.add_node("verification", verification_agent)
    workflow.add_node("underwriting", underwriting_agent)
    workflow.add_node("sanction", sanction_agent)
    
    # Set entry point
    workflow.set_entry_point("master")
    
    # Add conditional edges
    workflow.add_conditional_edges(
        "master",
        should_continue,
        {
            "sales": "sales",
            "verification": "verification",
            "underwriting": "underwriting",
            "sanction": "sanction",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "sales",
        should_continue,
        {
            "verification": "verification",
            "end": END  # Removed "sales" loop - if staying in sales, end workflow and wait for next message
        }
    )
    
    workflow.add_conditional_edges(
        "verification",
        should_continue,
        {
            "verification": "verification",  # Allow loop back for term modifications
            "underwriting": "underwriting",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "underwriting",
        should_continue,
        {
            "sanction": "sanction",
            "end": END  # Changed: Don't go back to master, just end and wait for user input
        }
    )
    
    workflow.add_edge("sanction", END)
    
    # Compile the graph (config is passed to invoke(), not compile())
    return workflow.compile()


# Global graph instance
agent_graph = create_agent_graph()

