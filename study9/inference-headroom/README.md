# How much room is left while a local model answers?

On a two-vCPU ARM host running a resident Qwen3.5-4B Q4_K_M model, CPU idle fell to 2–7% during nine two-second samples overlapping three sequential requests. Before the requests, the host reported 1.31 GiB of available RAM and no swap. The model process used 6.27 GiB of resident memory. This leaves little CPU room to add another latency-sensitive job while the model is answering.

| Synthetic turn | Full text | Generated tokens per second |
| --- | ---: | ---: |
| Clear decision with a time constraint | 9.90 s | 3.50 |
| Wait for a named prerequisite | 8.84 s | 4.29 |
| Pick an option subject to price and delivery | 13.39 s | 3.93 |

The requests used the existing inference lane, had zero reused prompt tokens, and ran one at a time. The first reply preserved the decision and timing. The second preserved the approval requirement and introduced an unsupported approver. The third declined to choose despite having enough information in the invented case. This is a capacity spot check with three examples, without a concurrent workload or an application rollout.

A separate four-CPU workstation snapshot during voice tests showed 11.1 GiB of available RAM and less than 1 MiB of free swap. The two machines were doing different work. These figures do not establish which machine would run the same model faster.

Prerendered audio can cover some of the voice wait. It does not create compute headroom for local generation or make a poor answer useful. The [browser study](../late-change/README.md) measures playback and factual-cue onset separately. The [headroom receipt](receipt.json) records the resource and timing samples.
