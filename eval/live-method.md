# Live benchmark protocol

The planner was Qwen2.5-1.5B-Instruct, Q4_K_M quantization, running on a local CPU through llama.cpp build b12815. Each turn sent the task transcript and the four tool schemas to the model. The two policies used the same prompt, temperature 0, a 256-token generation limit and an eight-turn cap. There was one baseline run and one recovery run per scenario, each with an empty draft store. The model had no access to the expected trajectory or answer.

## Reproduce the run

Download [the Qwen GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/blob/main/qwen2.5-1.5b-instruct-q4_k_m.gguf) and [llama.cpp b12815](https://github.com/ggml-org/llama.cpp/releases/tag/b12815). The weights used here have SHA-256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`.

```sh
llama-server -m /path/to/qwen2.5-1.5b-instruct-q4_k_m.gguf --host 127.0.0.1 --port 18875 --alias qwen2.5-1.5b-instruct -t 4 -c 8192 -np 1 --jinja
```

In a second shell, from the repository root:

```sh
export OPENAI_BASE_URL=http://127.0.0.1:18875/v1
export OPENAI_MODEL=qwen2.5-1.5b-instruct
python -m eval.report --live --traces my-live-traces.jsonl --input-rate 0 --output-rate 0 > my-live-results.md
```

On PowerShell, use `$env:OPENAI_BASE_URL='http://127.0.0.1:18875/v1'` and `$env:OPENAI_MODEL='qwen2.5-1.5b-instruct'`. Loopback inference needs no hosted API key. The evaluator emits all rows and returns exit code 1 if any recovery outcome or trajectory misses its target.

## Reading the evidence

- **Outcome** checks the terminal status, quantity, persisted draft, approval requests and required fault injection against the existing scenario definition. A scenario that ends before its fault is injected cannot demonstrate recovery from that fault.
- **Trajectory** additionally requires the expected sequence and number of turns. Independent reads can occur in either order. A correct answer following an extra repair turn can pass outcome and fail trajectory.
- **Usage** sums the prompt and completion counts returned by the inference server for every model turn, including rejected proposals. Repeated context counts toward the prompt total. At local input/output rates of zero the estimated API fee is $0. Hardware, energy and labor are outside that figure.
- **Trace** entries record rejected proposals or executed calls, observations, final responses and per-turn usage. The evaluator records `altered_turns` when it changes a model output to inject a scenario fault. Approvals in the benchmark come from the scenario fixture. The CLI asks the operator.

This is a single paired pass on 18 fixed tasks with one small model. It measures behavior under these controls and supplies examples for debugging. Repeated trials and additional models would be needed to estimate run-to-run variation or generalize the rates.
