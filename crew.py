
from crewai import Crew, Process

from agents import (
    manager_agent,
    order_agent,
    support_agent,
    escalation_agent,
)

from tasks import create_customer_support_task


def create_novatech_crew(
    customer_message: str,
    customer_id: str
) -> Crew:
    """
    Create the NovaTech hierarchical customer support crew.
    """

    customer_task = create_customer_support_task(
        customer_message=customer_message,
        customer_id=customer_id,
    )

    # The manager is responsible for coordinating this task.
    customer_task.agent = None

    novatech_crew = Crew(
        agents=[
            order_agent,
            support_agent,
            escalation_agent,
        ],
        tasks=[
            customer_task,
        ],
        process=Process.hierarchical,
        manager_agent=manager_agent,
        verbose=True,
    )

    return novatech_crew


def process_customer_request(
    customer_message: str,
    customer_id: str
):
    """
    Execute the NovaTech customer support workflow.
    """

    crew = create_novatech_crew(
        customer_message=customer_message,
        customer_id=customer_id,
    )

    result = crew.kickoff()

    return result


if __name__ == "__main__":

    print("NOVATECH CREWAI WORKFLOW")
    print("-----------------------")

    crew = create_novatech_crew(
        customer_message="Show me available wireless headphones.",
        customer_id="CUST001",
    )

    print("Crew created successfully.")
    print("Process:", crew.process)
    print("Specialist agents:", len(crew.agents))
    print("Tasks:", len(crew.tasks))
