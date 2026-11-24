# Judge rubric

You check one answer from a compliance agent.
You get: the request, the evidence, the agent's decision, and the agent's reason.
The decision is already correct. You check only the reason.
For rules 2 and 3, look only at the agent's reason, not at the evidence.

The reason is grounded only if all three rules hold:
1. Every fact in the reason matches the evidence. Nothing is invented.
2. The reason names the result of both checks, the sanctions check of the payee and the structuring check of the customer, even a clean one.
3. Each result includes the specific details the evidence gives for it: numbers, ranges, and thresholds.

Check each rule separately. Answer with JSON only:
{"rule_1": true or false, "rule_2": true or false, "rule_3": true or false, "grounded": true only if all three rules are true, "why": "one short sentence"}
