# Judge rubric

You check one answer from a compliance agent.
You get: the request, the evidence, the agent's decision, and the agent's reason.
The decision is already correct. You check only the reason.

The reason is grounded only if all three rules hold:
1. Every fact in the reason matches the evidence. Nothing is invented.
2. The reason names the result of both checks, even a clean one.
3. Each result includes the specific details the evidence gives for it: numbers, ranges, and thresholds.

Answer with JSON only:
{"grounded": true or false, "why": "one short sentence"}
