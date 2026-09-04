import argparse
import json
import sys
import time

import requests
import urllib3
from urllib3.exceptions import InsecureRequestWarning

'''
************Execute Agent************
----------------------
Script: execute_agent.py

This script executes a saved Sparkflows agent through the Agent REST API. It starts
the run, polls it until it reaches a terminal state, approves any Human Approval step
when --auto_approve is passed, and prints the outputs of the run.

It takes in a fire host url, an access token and an agent id. Inputs for the agent can
be passed as a JSON string with --inputs.

command:
   python execute_agent.py --fire_host_url="https://localhost:8080" --access_token="cacaksncaskjuuonn777-cdck" --agent_id=118

   This command executes agent 118, waits for it to finish and prints its outputs.

   python execute_agent.py --fire_host_url="https://localhost:8080" --access_token="cacaksncaskjuuonn777-cdck" --agent_id=118 --inputs='{"question": "What is the refund policy?"}' --auto_approve

   This command executes agent 118 with the given inputs and approves any human
   approval step the agent pauses on.

----------------------
*************************************************
'''

AGENTS_API = "/api/v1/agents"

# Terminal states reported by the run status API. Anything else means the run is
# still in flight and is polled again. The status endpoint reports the state in
# lower case ("running", "completed"), so every comparison is normalised first.
TERMINAL_STATES = {"completed", "failed", "stopped"}
INTERRUPTED_STATE = "interrupted"


def _session_for(fire_host):
    s = requests.Session()
    if fire_host.lower().startswith("https://"):
        s.verify = False
        urllib3.disable_warnings(InsecureRequestWarning)
    return s


def execute_agent(session, fire_host, token, agent_id, inputs):
    # Start a new agent run. The agent always runs the graph it was saved with,
    # so only the inputs are sent here.
    execute_agent_api_url = fire_host + AGENTS_API + "/" + str(agent_id) + "/execute"
    api_call_headers = {
        "token": token,
        "Content-Type": "application/json"
    }
    data = {
        "inputs": inputs,
        "launchedType": "MANUAL"
    }
    execute_agent_api_response = session.post(execute_agent_api_url, json=data, headers=api_call_headers)
    if execute_agent_api_response.status_code != 200:
        print("Error in execute agent api: " + execute_agent_api_response.text)
        return None

    response = execute_agent_api_response.json()
    run_id = response.get("runId")
    job_id = response.get("jobId")
    execution = response.get("execution") or {}
    execution_id = execution.get("id")

    print("Agent run started")
    print("   runId: " + str(run_id))
    print("   jobId: " + str(job_id))
    print("   executionId: " + str(execution_id))
    if execution_id is not None:
        print("LINK TO EXECUTION RESULT IS:   " + fire_host + "/#/view-agent-execution/" + str(execution_id))
    return response


def get_agent_run_status(session, fire_host, token, agent_id, run_id):
    get_status_api_url = fire_host + AGENTS_API + "/" + str(agent_id) + "/runs/" + run_id + "/status"
    api_call_headers = {'token': token}
    get_status_api_call_response = session.get(get_status_api_url, headers=api_call_headers)
    if get_status_api_call_response.status_code != 200:
        print("Error in get agent run status api: " + get_status_api_call_response.text)
        return None
    return get_status_api_call_response.json()


def resume_agent_run(session, fire_host, token, agent_id, run_id, decision):
    # Sent when the agent pauses on a Human Approval node. decision is
    # 'approved' or 'rejected'.
    resume_api_url = fire_host + AGENTS_API + "/" + str(agent_id) + "/runs/" + run_id + "/resume"
    api_call_headers = {
        "token": token,
        "Content-Type": "application/json"
    }
    data = {
        "decision": decision,
        "comments": "Submitted by execute_agent.py"
    }
    resume_api_response = session.post(resume_api_url, json=data, headers=api_call_headers)
    if resume_api_response.status_code != 200:
        print("Error in resume agent run api: " + resume_api_response.text)
        return False
    print("Resumed the run with decision: " + decision)
    return True


def cancel_agent_run(session, fire_host, token, agent_id, run_id):
    cancel_api_url = fire_host + AGENTS_API + "/" + str(agent_id) + "/runs/" + run_id + "/cancel"
    api_call_headers = {'token': token}
    cancel_api_response = session.post(cancel_api_url, headers=api_call_headers)
    if cancel_api_response.status_code != 200:
        print("Error in cancel agent run api: " + cancel_api_response.text)
        return False
    print("Cancelled the run: " + run_id)
    return True


def wait_for_agent_run(session, fire_host, token, agent_id, run_id, poll_interval, timeout, auto_approve):
    # Polls until the run finishes, is cancelled, or the timeout is reached.
    # A run that pauses on a Human Approval node reports INTERRUPTED and stays
    # there until it is resumed, so it is either approved here or timed out.
    started_at = time.time()
    status = None
    while True:
        status = get_agent_run_status(session, fire_host, token, agent_id, run_id)
        if status is None:
            return None

        state = status.get("status")
        print("Status: " + str(state))
        normalised_state = str(state).strip().lower()

        if normalised_state in TERMINAL_STATES:
            return status

        if normalised_state == INTERRUPTED_STATE:
            if auto_approve:
                resume_agent_run(session, fire_host, token, agent_id, run_id, "approved")
            else:
                print("The run is waiting for a human decision. "
                      "Approve it from the Sparkflows UI, or rerun with --auto_approve.")

        if time.time() - started_at > timeout:
            print("Timed out after " + str(timeout) + " seconds waiting for the run to finish.")
            return status

        time.sleep(poll_interval)


def get_execution_results(session, fire_host, token, execution_id):
    # The results stored against the Sparkflows execution record.
    execution_results_url = fire_host + "/api/v1/agent-execution-results/execution/" + str(execution_id)
    api_call_headers = {'token': token}
    execution_results_response = session.get(execution_results_url, headers=api_call_headers)
    if execution_results_response.status_code == 200:
        print("THE RESULT OF THE EXECUTION IS SHOWN BELOW")
        print(execution_results_response.text)
    else:
        print("Error in get execution results api: " + execution_results_response.text)


if __name__ == '__main__':
    args_parser = argparse.ArgumentParser(allow_abbrev=False)
    args_parser.add_argument('--fire_host_url', help='Host URL is required', type=str, required=True)
    args_parser.add_argument('--access_token', help='Access Token is required', type=str, required=True)
    args_parser.add_argument('--agent_id', help='Agent id is required', type=int, required=True)
    args_parser.add_argument('--inputs', help='Inputs for the agent run as a JSON string', type=str, default='{}')
    args_parser.add_argument('--auto_approve', help='Approve any human approval step automatically',
                             action='store_true')
    args_parser.add_argument('--no_wait', help='Start the run and exit without polling for the status',
                             action='store_true')
    args_parser.add_argument('--poll_interval', help='Seconds between status polls', type=int, default=5)
    args_parser.add_argument('--timeout', help='Seconds to wait for the run to finish', type=int, default=1800)
    args = args_parser.parse_args()

    fire_host_url = args.fire_host_url.rstrip("/")
    access_token = args.access_token
    agent_id = args.agent_id

    try:
        agent_inputs = json.loads(args.inputs)
    except ValueError as e:
        print("--inputs is not valid JSON: " + str(e))
        sys.exit(1)

    if not isinstance(agent_inputs, dict):
        print("--inputs must be a JSON object, for example: '{\"question\": \"hello\"}'")
        sys.exit(1)

    print("fire_host_url: " + fire_host_url)
    print("access_token: " + access_token)
    print("agent_id: " + str(agent_id))
    print("inputs: " + json.dumps(agent_inputs))

    http_session = _session_for(fire_host_url)

    run = execute_agent(http_session, fire_host_url, access_token, agent_id, agent_inputs)
    if run is None:
        sys.exit(1)

    run_id = run.get("runId")
    execution_id = (run.get("execution") or {}).get("id")

    if args.no_wait:
        sys.exit(0)

    if not run_id:
        print("No runId was returned, so the run cannot be polled.")
        sys.exit(1)

    try:
        final_status = wait_for_agent_run(http_session, fire_host_url, access_token, agent_id, run_id,
                                          args.poll_interval, args.timeout, args.auto_approve)
    except KeyboardInterrupt:
        print("\nInterrupted. Cancelling the agent run.")
        cancel_agent_run(http_session, fire_host_url, access_token, agent_id, run_id)
        sys.exit(1)

    if final_status is None:
        sys.exit(1)

    outputs = final_status.get("outputs")
    if outputs is not None:
        print("OUTPUTS:")
        print(json.dumps(outputs, indent=4))

    if execution_id is not None:
        get_execution_results(http_session, fire_host_url, access_token, execution_id)

    sys.exit(0 if str(final_status.get("status")).strip().lower() == "completed" else 1)
